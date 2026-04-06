import json
import os
from pathlib import Path
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods


import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from mcp_playground.agent_runner import run_agent


CHAT_DIR = Path(settings.BASE_DIR) / 'chatting'


def get_chat_file(chat_key):
    CHAT_DIR.mkdir(exist_ok=True)
    # Sanitize filename — only allow alphanumeric, underscore, hyphen
    safe_key = "".join(c for c in chat_key if c.isalnum() or c in ('_', '-'))
    return CHAT_DIR / f"{safe_key}.json"


@csrf_exempt
@require_http_methods(["GET", "POST"])
def messages(request, chat_key):
    chat_file = get_chat_file(chat_key)

    if request.method == "GET":
        if not chat_file.exists():
            return JsonResponse([], safe=False)
        with open(chat_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return JsonResponse(data, safe=False)

    if request.method == "POST":
        body = json.loads(request.body)
        messages_data = body.get('messages', [])
        with open(chat_file, 'w', encoding='utf-8') as f:
            json.dump(messages_data, f, ensure_ascii=False, indent=2)
        return JsonResponse({'status': 'saved', 'file': chat_file.name})
    

@csrf_exempt
@require_http_methods(["POST"])
def agent_reply(request, chat_key):
    """
    POST { history: [{role, content}...], message: "user text" }
    Returns { reply: "ai response text" }
    Calls MCP agent and returns its response.
    """
    try:
        body = json.loads(request.body)
        user_message = body.get('message', '').strip()
        history = body.get('history', [])

        if not user_message:
            return JsonResponse({'error': 'message is required'}, status=400)

        reply = run_agent(history, user_message)
        return JsonResponse({'reply': reply})

    except Exception as e:
        return JsonResponse({'error': str(e)[:300]}, status=500)