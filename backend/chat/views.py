import json
import os
from pathlib import Path
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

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