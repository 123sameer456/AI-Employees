import json
import os
from pathlib import Path
from django.conf import settings
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated


import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from mcp_playground.agent_runner import run_agent


CHAT_DIR = Path(settings.BASE_DIR) / 'chatting'


def get_chat_file(user, chat_key):
    # Sanitize user string
    safe_user = f"user_{user.id}_{''.join(c for c in user.username if c.isalnum() or c in ('_','-'))}"
    user_dir = CHAT_DIR / safe_user
    user_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize filename
    safe_key = "".join(c for c in chat_key if c.isalnum() or c in ('_', '-'))
    return user_dir / f"{safe_key}.json"


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def messages(request, chat_key):
    chat_file = get_chat_file(request.user, chat_key)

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
    

@api_view(["POST"])
@permission_classes([IsAuthenticated])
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

        # Authenticate user from Token
        platform_keys = getattr(request.user, 'profile', None)
        if platform_keys:
            platform_keys = platform_keys.platform_keys
        else:
            platform_keys = {}

        reply = run_agent(history, user_message, platform_keys)
        return JsonResponse({'reply': reply})

    except Exception as e:
        return JsonResponse({'error': str(e)[:300]}, status=500)