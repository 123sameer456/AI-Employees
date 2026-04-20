"""
tool_utils.py — Shared utilities for MCP tool filtering across agent_runner and team_runner.

Centralises:
  - INTEGRATION_TOOL_MAP: maps integration heading keywords → MCP tool prefixes
  - get_tool_prefixes()  : converts DB integration names to prefix lists
  - make_prefix_filter() : returns a tool_filter callable for MCPServerStdio

Usage (correct SDK pattern from dynamic_tool_filtering.md):
    server = MCPServerStdio(
        params={...},
        tool_filter=make_prefix_filter(["fb_", "ig_"]),
    )

Do NOT subclass MCPServerStdio and override list_tools() — the SDK passes
extra positional arguments to it that break naive overrides.
"""

from agents.mcp import MCPServerStdio  # noqa: F401  (re-exported for convenience)

# ── Integration heading keywords → MCP tool name prefixes ────────────────────
#
# Keys are lowercase substrings to match against the Integration.heading field.
# Values are the tool name prefixes used in server.py.
# Convention: every tool in server.py starts with <prefix>_ e.g. fb_create_post.
#
INTEGRATION_TOOL_MAP: dict[str, list[str]] = {
    # Social — Meta family
    "facebook":  ["fb_"],
    "instagram": ["ig_"],
    "threads":   ["threads_"],
    "thread":    ["threads_"],      # alias
    "meta":      ["fb_", "ig_", "threads_"],

    # Professional / messaging
    "linkedin":  ["linkedin_"],
    "slack":     ["slack_"],

    # Web / search
    "web":       ["web_"],
    "search":    ["web_"],
    "tavily":    ["web_"],

    # File storage
    "dropbox":   ["dropbox_"],

    # Google Workspace (individual services)
    "gmail":     ["gmail_"],
    "sheets":    ["sheets_"],
    "drive":     ["drive_"],
    "calendar":  ["calendar_"],
    "docs":      ["docs_"],
    "meet":      ["meet_"],
    "forms":     ["forms_"],
    "youtube":   ["youtube_"],

    # Google Workspace (umbrella keyword)
    "google":    ["sheets_", "docs_", "drive_", "gmail_", "calendar_",
                  "meet_", "forms_", "youtube_"],

    # Image generation
    "image":     ["openai_", "nanobana_"],
    "openai":    ["openai_"],
    "nanobana":  ["nanobana_"],
    "dall":      ["openai_"],       # DALL-E alias
}


def get_tool_prefixes(integration_headings: list[str]) -> list[str]:
    """
    Map integration names (from DB Integration.heading) to MCP tool prefixes.

    Args:
        integration_headings: list of integration heading strings, e.g. ["Facebook", "Slack"]

    Returns:
        Deduplicated sorted list of tool prefixes, e.g. ["fb_", "slack_"]
    """
    prefixes: set[str] = set()
    for heading in integration_headings:
        heading_lower = heading.lower()
        for keyword, tool_prefixes in INTEGRATION_TOOL_MAP.items():
            if keyword in heading_lower:
                prefixes.update(tool_prefixes)
    return sorted(prefixes)


def make_prefix_filter(allowed_prefixes: list[str]):
    """
    Returns a tool_filter callable accepted by MCPServerStdio (and other SDK
    MCP server classes) that only exposes tools whose names start with one of
    the given prefixes.

    If allowed_prefixes is empty, returns None so MCPServerStdio uses NO filter
    and all tools are available (useful for admin / Team Lead agents).

    The returned callable matches the SDK's expected signature:
        async def filter(context: ToolFilterContext, tool) -> bool

    Usage:
        server = MCPServerStdio(
            params={...},
            tool_filter=make_prefix_filter(["fb_", "slack_"]),
        )
    """
    if not allowed_prefixes:
        return None  # No restriction — all tools visible

    async def _prefix_filter(context, tool) -> bool:
        return any(tool.name.startswith(pfx) for pfx in allowed_prefixes)

    return _prefix_filter
