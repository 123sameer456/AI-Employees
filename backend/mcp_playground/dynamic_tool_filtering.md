
The [Model context protocol](https://modelcontextprotocol.io/introduction) (MCP) standardises how applications expose tools and context to language models. From the official documentation:

> MCP is an open protocol that standardizes how applications provide context to LLMs. Think of MCP like a USB-C port for AI applications. Just as USB-C provides a standardized way to connect your devices to various peripherals and accessories, MCP provides a standardized way to connect AI models to different data sources and tools.

The Agents Python SDK understands multiple MCP transports. This lets you reuse existing MCP servers or build your own to expose filesystem, HTTP, or connector backed tools to an agent.

Choosing an MCP integration
---------------------------

Before wiring an MCP server into an agent decide where the tool calls should execute and which transports you can reach. The matrix below summarises the options that the Python SDK supports.

What you need

Recommended option

Let OpenAI's Responses API call a publicly reachable MCP server on the model's behalf

**Hosted MCP server tools** via [`HostedMCPTool`](../ref/tool/#agents.tool.HostedMCPTool "HostedMCPTool
dataclass
")

Connect to Streamable HTTP servers that you run locally or remotely

**Streamable HTTP MCP servers** via [`MCPServerStreamableHttp`](../ref/mcp/server/#agents.mcp.server.MCPServerStreamableHttp "MCPServerStreamableHttp")

Talk to servers that implement HTTP with Server-Sent Events

**HTTP with SSE MCP servers** via [`MCPServerSse`](../ref/mcp/server/#agents.mcp.server.MCPServerSse "MCPServerSse")

Launch a local process and communicate over stdin/stdout

**stdio MCP servers** via [`MCPServerStdio`](../ref/mcp/server/#agents.mcp.server.MCPServerStdio "MCPServerStdio")

The sections below walk through each option, how to configure it, and when to prefer one transport over another.

Agent-level MCP configuration
-----------------------------

In addition to choosing a transport, you can tune how MCP tools are prepared by setting `Agent.mcp_config`.

`[](#__codelineno-0-1)from agents import Agent [](#__codelineno-0-2)[](#__codelineno-0-3)agent = Agent(     [](#__codelineno-0-4)    name="Assistant",    [](#__codelineno-0-5)    mcp_servers=[server],    [](#__codelineno-0-6)    mcp_config={        [](#__codelineno-0-7)        # Try to convert MCP tool schemas to strict JSON schema.        [](#__codelineno-0-8)        "convert_schemas_to_strict": True,        [](#__codelineno-0-9)        # If None, MCP tool failures are raised as exceptions instead of        [](#__codelineno-0-10)        # returning model-visible error text.        [](#__codelineno-0-11)        "failure_error_function": None,    [](#__codelineno-0-12)    }, [](#__codelineno-0-13))`

Notes:

*   `convert_schemas_to_strict` is best-effort. If a schema cannot be converted, the original schema is used.
*   `failure_error_function` controls how MCP tool call failures are surfaced to the model.
*   When `failure_error_function` is unset, the SDK uses the default tool error formatter.
*   Server-level `failure_error_function` overrides `Agent.mcp_config["failure_error_function"]` for that server.

Shared patterns across transports
---------------------------------

After you choose a transport, most integrations need the same follow-up decisions:

*   How to expose only a subset of tools ([Tool filtering](#tool-filtering)).
*   Whether the server also provides reusable prompts ([Prompts](#prompts)).
*   Whether `list_tools()` should be cached ([Caching](#caching)).
*   How MCP activity appears in traces ([Tracing](#tracing)).

For local MCP servers (`MCPServerStdio`, `MCPServerSse`, `MCPServerStreamableHttp`), approval policies and per-call `_meta` payloads are also shared concepts. The Streamable HTTP section shows the most complete examples, and the same patterns apply to the other local transports.

1\. Hosted MCP server tools
---------------------------

Hosted tools push the entire tool round-trip into OpenAI's infrastructure. Instead of your code listing and calling tools, the [`HostedMCPTool`](../ref/tool/#agents.tool.HostedMCPTool "HostedMCPTool
dataclass
") forwards a server label (and optional connector metadata) to the Responses API. The model lists the remote server's tools and invokes them without an extra callback to your Python process. Hosted tools currently work with OpenAI models that support the Responses API's hosted MCP integration.

### Basic hosted MCP tool

Create a hosted tool by adding a [`HostedMCPTool`](../ref/tool/#agents.tool.HostedMCPTool "HostedMCPTool
dataclass
") to the agent's `tools` list. The `tool_config` dict mirrors the JSON you would send to the REST API:

`[](#__codelineno-1-1)import asyncio [](#__codelineno-1-2)[](#__codelineno-1-3)from agents import Agent, HostedMCPTool, Runner [](#__codelineno-1-4)[](#__codelineno-1-5)async def main() -> None:     [](#__codelineno-1-6)    agent = Agent(        [](#__codelineno-1-7)        name="Assistant",        [](#__codelineno-1-8)        tools=[            [](#__codelineno-1-9)            HostedMCPTool(                [](#__codelineno-1-10)                tool_config={                    [](#__codelineno-1-11)                    "type": "mcp",                    [](#__codelineno-1-12)                    "server_label": "gitmcp",                    [](#__codelineno-1-13)                    "server_url": "https://gitmcp.io/openai/codex",                    [](#__codelineno-1-14)                    "require_approval": "never",                [](#__codelineno-1-15)                }            [](#__codelineno-1-16)            )        [](#__codelineno-1-17)        ],    [](#__codelineno-1-18)    ) [](#__codelineno-1-19)    [](#__codelineno-1-20)    result = await Runner.run(agent, "Which language is this repository written in?")    [](#__codelineno-1-21)    print(result.final_output) [](#__codelineno-1-22)[](#__codelineno-1-23)asyncio.run(main())`

The hosted server exposes its tools automatically; you do not add it to `mcp_servers`.

If you want hosted tool search to load a hosted MCP server lazily, set `tool_config["defer_loading"] = True` and add [`ToolSearchTool`](../ref/tool/#agents.tool.ToolSearchTool "ToolSearchTool
dataclass
") to the agent. This is supported only on OpenAI Responses models. See [Tools](../tools/#hosted-tool-search) for the complete tool-search setup and constraints.

### Streaming hosted MCP results

Hosted tools support streaming results in exactly the same way as function tools. Use `Runner.run_streamed` to consume incremental MCP output while the model is still working:

`[](#__codelineno-2-1)result = Runner.run_streamed(agent, "Summarise this repository's top languages") [](#__codelineno-2-2)async for event in result.stream_events():     [](#__codelineno-2-3)    if event.type == "run_item_stream_event":        [](#__codelineno-2-4)        print(f"Received: {event.item}") [](#__codelineno-2-5)print(result.final_output)`

### Optional approval flows

If a server can perform sensitive operations you can require human or programmatic approval before each tool execution. Configure `require_approval` in the `tool_config` with either a single policy (`"always"`, `"never"`) or a dict mapping tool names to policies. To make the decision inside Python, provide an `on_approval_request` callback.

`[](#__codelineno-3-1)from agents import MCPToolApprovalFunctionResult, MCPToolApprovalRequest [](#__codelineno-3-2)[](#__codelineno-3-3)SAFE_TOOLS = {"read_project_metadata"} [](#__codelineno-3-4)[](#__codelineno-3-5)def approve_tool(request: MCPToolApprovalRequest) -> MCPToolApprovalFunctionResult:     [](#__codelineno-3-6)    if request.data.name in SAFE_TOOLS:        [](#__codelineno-3-7)        return {"approve": True}    [](#__codelineno-3-8)    return {"approve": False, "reason": "Escalate to a human reviewer"} [](#__codelineno-3-9)[](#__codelineno-3-10)agent = Agent(     [](#__codelineno-3-11)    name="Assistant",    [](#__codelineno-3-12)    tools=[        [](#__codelineno-3-13)        HostedMCPTool(            [](#__codelineno-3-14)            tool_config={                [](#__codelineno-3-15)                "type": "mcp",                [](#__codelineno-3-16)                "server_label": "gitmcp",                [](#__codelineno-3-17)                "server_url": "https://gitmcp.io/openai/codex",                [](#__codelineno-3-18)                "require_approval": "always",            [](#__codelineno-3-19)            },            [](#__codelineno-3-20)            on_approval_request=approve_tool,        [](#__codelineno-3-21)        )    [](#__codelineno-3-22)    ], [](#__codelineno-3-23))`

The callback can be synchronous or asynchronous and is invoked whenever the model needs approval data to keep running.

### Connector-backed hosted servers

Hosted MCP also supports OpenAI connectors. Instead of specifying a `server_url`, supply a `connector_id` and an access token. The Responses API handles authentication and the hosted server exposes the connector's tools.

`[](#__codelineno-4-1)import os [](#__codelineno-4-2)[](#__codelineno-4-3)HostedMCPTool(     [](#__codelineno-4-4)    tool_config={        [](#__codelineno-4-5)        "type": "mcp",        [](#__codelineno-4-6)        "server_label": "google_calendar",        [](#__codelineno-4-7)        "connector_id": "connector_googlecalendar",        [](#__codelineno-4-8)        "authorization": os.environ["GOOGLE_CALENDAR_AUTHORIZATION"],        [](#__codelineno-4-9)        "require_approval": "never",    [](#__codelineno-4-10)    } [](#__codelineno-4-11))`

Fully working hosted tool samples—including streaming, approvals, and connectors—live in [`examples/hosted_mcp`](https://github.com/openai/openai-agents-python/tree/main/examples/hosted_mcp).

2\. Streamable HTTP MCP servers
-------------------------------

When you want to manage the network connection yourself, use [`MCPServerStreamableHttp`](../ref/mcp/server/#agents.mcp.server.MCPServerStreamableHttp "MCPServerStreamableHttp"). Streamable HTTP servers are ideal when you control the transport or want to run the server inside your own infrastructure while keeping latency low.

`[](#__codelineno-5-1)import asyncio [](#__codelineno-5-2)import os [](#__codelineno-5-3)[](#__codelineno-5-4)from agents import Agent, Runner [](#__codelineno-5-5)from agents.mcp import MCPServerStreamableHttp [](#__codelineno-5-6)from agents.model_settings import ModelSettings [](#__codelineno-5-7)[](#__codelineno-5-8)async def main() -> None:     [](#__codelineno-5-9)    token = os.environ["MCP_SERVER_TOKEN"]    [](#__codelineno-5-10)    async with MCPServerStreamableHttp(        [](#__codelineno-5-11)        name="Streamable HTTP Python Server",        [](#__codelineno-5-12)        params={            [](#__codelineno-5-13)            "url": "http://localhost:8000/mcp",            [](#__codelineno-5-14)            "headers": {"Authorization": f"Bearer {token}"},            [](#__codelineno-5-15)            "timeout": 10,        [](#__codelineno-5-16)        },        [](#__codelineno-5-17)        cache_tools_list=True,        [](#__codelineno-5-18)        max_retry_attempts=3,    [](#__codelineno-5-19)    ) as server:        [](#__codelineno-5-20)        agent = Agent(            [](#__codelineno-5-21)            name="Assistant",            [](#__codelineno-5-22)            instructions="Use the MCP tools to answer the questions.",            [](#__codelineno-5-23)            mcp_servers=[server],            [](#__codelineno-5-24)            model_settings=ModelSettings(tool_choice="required"),        [](#__codelineno-5-25)        ) [](#__codelineno-5-26)        [](#__codelineno-5-27)        result = await Runner.run(agent, "Add 7 and 22.")        [](#__codelineno-5-28)        print(result.final_output) [](#__codelineno-5-29)[](#__codelineno-5-30)asyncio.run(main())`

The constructor accepts additional options:

*   `client_session_timeout_seconds` controls HTTP read timeouts.
*   `use_structured_content` toggles whether `tool_result.structured_content` is preferred over textual output.
*   `max_retry_attempts` and `retry_backoff_seconds_base` add automatic retries for `list_tools()` and `call_tool()`.
*   `tool_filter` lets you expose only a subset of tools (see [Tool filtering](#tool-filtering)).
*   `require_approval` enables human-in-the-loop approval policies on local MCP tools.
*   `failure_error_function` customizes model-visible MCP tool failure messages; set it to `None` to raise errors instead.
*   `tool_meta_resolver` injects per-call MCP `_meta` payloads before `call_tool()`.

### Approval policies for local MCP servers

`MCPServerStdio`, `MCPServerSse`, and `MCPServerStreamableHttp` all accept `require_approval`.

Supported forms:

*   `"always"` or `"never"` for all tools.
*   `True` / `False` (equivalent to always/never).
*   A per-tool map, for example `{"delete_file": "always", "read_file": "never"}`.
*   A grouped object: `{"always": {"tool_names": [...]}, "never": {"tool_names": [...]}}`.

`[](#__codelineno-6-1)async with MCPServerStreamableHttp(     [](#__codelineno-6-2)    name="Filesystem MCP",    [](#__codelineno-6-3)    params={"url": "http://localhost:8000/mcp"},    [](#__codelineno-6-4)    require_approval={"always": {"tool_names": ["delete_file"]}}, [](#__codelineno-6-5)) as server:     [](#__codelineno-6-6)    ...`

For a full pause/resume flow, see [Human-in-the-loop](../human_in_the_loop/) and `examples/mcp/get_all_mcp_tools_example/main.py`.

### Per-call metadata with `tool_meta_resolver`

Use `tool_meta_resolver` when your MCP server expects request metadata in `_meta` (for example, tenant IDs or trace context). The example below assumes you pass a `dict` as `context` to `Runner.run(...)`.

`[](#__codelineno-7-1)from agents.mcp import MCPServerStreamableHttp, MCPToolMetaContext [](#__codelineno-7-2) [](#__codelineno-7-3)[](#__codelineno-7-4)def resolve_meta(context: MCPToolMetaContext) -> dict[str, str] | None:     [](#__codelineno-7-5)    run_context_data = context.run_context.context or {}    [](#__codelineno-7-6)    tenant_id = run_context_data.get("tenant_id")    [](#__codelineno-7-7)    if tenant_id is None:        [](#__codelineno-7-8)        return None    [](#__codelineno-7-9)    return {"tenant_id": str(tenant_id), "source": "agents-sdk"} [](#__codelineno-7-10) [](#__codelineno-7-11)[](#__codelineno-7-12)server = MCPServerStreamableHttp(     [](#__codelineno-7-13)    name="Metadata-aware MCP",    [](#__codelineno-7-14)    params={"url": "http://localhost:8000/mcp"},    [](#__codelineno-7-15)    tool_meta_resolver=resolve_meta, [](#__codelineno-7-16))`

If your run context is a Pydantic model, dataclass, or custom class, read the tenant ID with attribute access instead.

### MCP tool outputs: text and images

When an MCP tool returns image content, the SDK maps it to image tool output entries automatically. Mixed text/image responses are forwarded as a list of output items, so agents can consume MCP image results the same way they consume image output from regular function tools.

3\. HTTP with SSE MCP servers
-----------------------------

Warning

The MCP project has deprecated the Server-Sent Events transport. Prefer Streamable HTTP or stdio for new integrations and keep SSE only for legacy servers.

If the MCP server implements the HTTP with SSE transport, instantiate [`MCPServerSse`](../ref/mcp/server/#agents.mcp.server.MCPServerSse "MCPServerSse"). Apart from the transport, the API is identical to the Streamable HTTP server.

`[](#__codelineno-8-1)from agents import Agent, Runner [](#__codelineno-8-2)from agents.model_settings import ModelSettings [](#__codelineno-8-3)from agents.mcp import MCPServerSse [](#__codelineno-8-4)[](#__codelineno-8-5)workspace_id = "demo-workspace" [](#__codelineno-8-6)[](#__codelineno-8-7)async with MCPServerSse(     [](#__codelineno-8-8)    name="SSE Python Server",    [](#__codelineno-8-9)    params={        [](#__codelineno-8-10)        "url": "http://localhost:8000/sse",        [](#__codelineno-8-11)        "headers": {"X-Workspace": workspace_id},    [](#__codelineno-8-12)    },    [](#__codelineno-8-13)    cache_tools_list=True, [](#__codelineno-8-14)) as server:     [](#__codelineno-8-15)    agent = Agent(        [](#__codelineno-8-16)        name="Assistant",        [](#__codelineno-8-17)        mcp_servers=[server],        [](#__codelineno-8-18)        model_settings=ModelSettings(tool_choice="required"),    [](#__codelineno-8-19)    )    [](#__codelineno-8-20)    result = await Runner.run(agent, "What's the weather in Tokyo?")    [](#__codelineno-8-21)    print(result.final_output)`

4\. stdio MCP servers
---------------------

For MCP servers that run as local subprocesses, use [`MCPServerStdio`](../ref/mcp/server/#agents.mcp.server.MCPServerStdio "MCPServerStdio"). The SDK spawns the process, keeps the pipes open, and closes them automatically when the context manager exits. This option is helpful for quick proofs of concept or when the server only exposes a command line entry point.

`[](#__codelineno-9-1)from pathlib import Path [](#__codelineno-9-2)from agents import Agent, Runner [](#__codelineno-9-3)from agents.mcp import MCPServerStdio [](#__codelineno-9-4)[](#__codelineno-9-5)current_dir = Path(__file__).parent [](#__codelineno-9-6)samples_dir = current_dir / "sample_files" [](#__codelineno-9-7)[](#__codelineno-9-8)async with MCPServerStdio(     [](#__codelineno-9-9)    name="Filesystem Server via npx",    [](#__codelineno-9-10)    params={        [](#__codelineno-9-11)        "command": "npx",        [](#__codelineno-9-12)        "args": ["-y", "@modelcontextprotocol/server-filesystem", str(samples_dir)],    [](#__codelineno-9-13)    }, [](#__codelineno-9-14)) as server:     [](#__codelineno-9-15)    agent = Agent(        [](#__codelineno-9-16)        name="Assistant",        [](#__codelineno-9-17)        instructions="Use the files in the sample directory to answer questions.",        [](#__codelineno-9-18)        mcp_servers=[server],    [](#__codelineno-9-19)    )    [](#__codelineno-9-20)    result = await Runner.run(agent, "List the files available to you.")    [](#__codelineno-9-21)    print(result.final_output)`

5\. MCP server manager
----------------------

When you have multiple MCP servers, use `MCPServerManager` to connect them up front and expose the connected subset to your agents. See the [MCPServerManager API reference](../ref/mcp/manager/) for constructor options and reconnect behavior.

`[](#__codelineno-10-1)from agents import Agent, Runner [](#__codelineno-10-2)from agents.mcp import MCPServerManager, MCPServerStreamableHttp [](#__codelineno-10-3)[](#__codelineno-10-4)servers = [     [](#__codelineno-10-5)    MCPServerStreamableHttp(name="calendar", params={"url": "http://localhost:8000/mcp"}),    [](#__codelineno-10-6)    MCPServerStreamableHttp(name="docs", params={"url": "http://localhost:8001/mcp"}), [](#__codelineno-10-7)] [](#__codelineno-10-8)[](#__codelineno-10-9)async with MCPServerManager(servers) as manager:     [](#__codelineno-10-10)    agent = Agent(        [](#__codelineno-10-11)        name="Assistant",        [](#__codelineno-10-12)        instructions="Use MCP tools when they help.",        [](#__codelineno-10-13)        mcp_servers=manager.active_servers,    [](#__codelineno-10-14)    )    [](#__codelineno-10-15)    result = await Runner.run(agent, "Which MCP tools are available?")    [](#__codelineno-10-16)    print(result.final_output)`

Key behaviors:

*   `active_servers` includes only successfully connected servers when `drop_failed_servers=True` (the default).
*   Failures are tracked in `failed_servers` and `errors`.
*   Set `strict=True` to raise on the first connection failure.
*   Call `reconnect(failed_only=True)` to retry failed servers, or `reconnect(failed_only=False)` to restart all servers.
*   Use `connect_timeout_seconds`, `cleanup_timeout_seconds`, and `connect_in_parallel` to tune lifecycle behavior.

Common server capabilities
--------------------------

The sections below apply across MCP server transports (with the exact API surface depending on the server class).

Tool filtering
--------------

Each MCP server supports tool filters so that you can expose only the functions that your agent needs. Filtering can happen at construction time or dynamically per run.

### Static tool filtering

Use [`create_static_tool_filter`](../ref/mcp/util/#agents.mcp.util.create_static_tool_filter "create_static_tool_filter") to configure simple allow/block lists:

`[](#__codelineno-11-1)from pathlib import Path [](#__codelineno-11-2)[](#__codelineno-11-3)from agents.mcp import MCPServerStdio, create_static_tool_filter [](#__codelineno-11-4)[](#__codelineno-11-5)samples_dir = Path("/path/to/files") [](#__codelineno-11-6)[](#__codelineno-11-7)filesystem_server = MCPServerStdio(     [](#__codelineno-11-8)    params={        [](#__codelineno-11-9)        "command": "npx",        [](#__codelineno-11-10)        "args": ["-y", "@modelcontextprotocol/server-filesystem", str(samples_dir)],    [](#__codelineno-11-11)    },    [](#__codelineno-11-12)    tool_filter=create_static_tool_filter(allowed_tool_names=["read_file", "write_file"]), [](#__codelineno-11-13))`

When both `allowed_tool_names` and `blocked_tool_names` are supplied the SDK applies the allow-list first and then removes any blocked tools from the remaining set.

### Dynamic tool filtering

For more elaborate logic pass a callable that receives a [`ToolFilterContext`](../ref/mcp/util/#agents.mcp.util.ToolFilterContext "ToolFilterContext
dataclass
"). The callable can be synchronous or asynchronous and returns `True` when the tool should be exposed.

`[](#__codelineno-12-1)from pathlib import Path [](#__codelineno-12-2)[](#__codelineno-12-3)from agents.mcp import MCPServerStdio, ToolFilterContext [](#__codelineno-12-4)[](#__codelineno-12-5)samples_dir = Path("/path/to/files") [](#__codelineno-12-6)[](#__codelineno-12-7)async def context_aware_filter(context: ToolFilterContext, tool) -> bool:     [](#__codelineno-12-8)    if context.agent.name == "Code Reviewer" and tool.name.startswith("danger_"):        [](#__codelineno-12-9)        return False    [](#__codelineno-12-10)    return True [](#__codelineno-12-11)[](#__codelineno-12-12)async with MCPServerStdio(     [](#__codelineno-12-13)    params={        [](#__codelineno-12-14)        "command": "npx",        [](#__codelineno-12-15)        "args": ["-y", "@modelcontextprotocol/server-filesystem", str(samples_dir)],    [](#__codelineno-12-16)    },    [](#__codelineno-12-17)    tool_filter=context_aware_filter, [](#__codelineno-12-18)) as server:     [](#__codelineno-12-19)    ...`

The filter context exposes the active `run_context`, the `agent` requesting the tools, and the `server_name`.

Prompts
-------

MCP servers can also provide prompts that dynamically generate agent instructions. Servers that support prompts expose two methods:

*   `list_prompts()` enumerates the available prompt templates.
*   `get_prompt(name, arguments)` fetches a concrete prompt, optionally with parameters.

`[](#__codelineno-13-1)from agents import Agent [](#__codelineno-13-2)[](#__codelineno-13-3)prompt_result = await server.get_prompt(     [](#__codelineno-13-4)    "generate_code_review_instructions",    [](#__codelineno-13-5)    {"focus": "security vulnerabilities", "language": "python"}, [](#__codelineno-13-6)) [](#__codelineno-13-7)instructions = prompt_result.messages[0].content.text [](#__codelineno-13-8)[](#__codelineno-13-9)agent = Agent(     [](#__codelineno-13-10)    name="Code Reviewer",    [](#__codelineno-13-11)    instructions=instructions,    [](#__codelineno-13-12)    mcp_servers=[server], [](#__codelineno-13-13))`

Caching
-------

Every agent run calls `list_tools()` on each MCP server. Remote servers can introduce noticeable latency, so all of the MCP server classes expose a `cache_tools_list` option. Set it to `True` only if you are confident that the tool definitions do not change frequently. To force a fresh list later, call `invalidate_tools_cache()` on the server instance.

Tracing
-------

[Tracing](../tracing/) automatically captures MCP activity, including:

1.  Calls to the MCP server to list tools.
2.  MCP-related information on tool calls.

![MCP Tracing Screenshot](../assets/images/mcp-tracing.jpg)

Further reading
---------------

*   [Model Context Protocol](https://modelcontextprotocol.io/) – the specification and design guides.
*   [examples/mcp](https://github.com/openai/openai-agents-python/tree/main/examples/mcp) – runnable stdio, SSE, and Streamable HTTP samples.
*   [examples/hosted\_mcp](https://github.com/openai/openai-agents-python/tree/main/examples/hosted_mcp) – complete hosted MCP demonstrations including approvals and connectors.

var target=document.getElementById(location.hash.slice(1));target&&target.name&&(target.checked=target.name.startsWith("\_\_tabbed\_"))

Copied to clipboard

{"base": "..", "features": \["content.code.copy", "content.code.select", "navigation.path", "navigation.sections", "content.code.annotate"\], "search": "../assets/javascripts/workers/search.d50fe291.min.js", "tags": null, "translations": {"clipboard.copied": "Copied to clipboard", "clipboard.copy": "Copy to clipboard", "search.result.more.one": "1 more on this page", "search.result.more.other": "# more on this page", "search.result.none": "No matching documents", "search.result.one": "1 matching document", "search.result.other": "# matching documents", "search.result.placeholder": "Type to start searching", "search.result.term.missing": "Missing", "select.version": "Select version"}, "version": null}