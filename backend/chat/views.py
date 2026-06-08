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
from mcp_playground.team_runner import (
    run_team_mention_mode,
    run_team_autonomous_mode,
    get_tool_prefixes,
)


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
    POST {
        history: [{role, content}...],
        message: "user text",
        employee_id: <int>   # optional — ID of the AIEmployee being chatted with
    }
    Returns { reply: "ai response text" }

    If employee_id is provided:
      - Fetches the employee + its integrations from DB
      - Builds a dynamic system prompt from name/title/JD/position/integrations
      - Filters MCP tools to only those allowed by the employee's integrations
    If employee_id is missing, falls back to the generic all-tools behavior.
    """
    try:
        body = json.loads(request.body)
        user_message = body.get('message', '').strip()
        history = body.get('history', [])
        employee_id = body.get('employee_id')

        if not user_message:
            return JsonResponse({'error': 'message is required'}, status=400)

        # Build platform_keys from AccountIntegration table (per-account keys)
        from integrations.models import AccountIntegration as AcctInt
        profile = getattr(request.user, 'profile', None)
        if profile:
            platform_keys = {
                ai.key_env_name: ai.api_key
                for ai in AcctInt.objects.filter(profile=profile).select_related('integration')
            }
        else:
            platform_keys = {}

        user_dir = CHAT_DIR / f"user_{request.user.id}_{''.join(c for c in request.user.username if c.isalnum() or c in ('_','-'))}"
        user_dir.mkdir(parents=True, exist_ok=True)
        platform_keys["USER_CHAT_DIR"] = str(user_dir)

        # Build employee_data if an employee_id was supplied
        employee_data = None
        if employee_id:
            try:
                from integrations.models import AIEmployee
                from mcp_playground.tool_utils import get_tool_prefixes

                emp = AIEmployee.objects.prefetch_related('integrations').get(
                    id=employee_id, profile=profile
                )
                from integrations.models import UserIntegration
                active_user_ints = UserIntegration.objects.filter(profile=profile, status='active').values_list('integration_id', flat=True)
                integration_names = list(
                    emp.integrations.filter(id__in=active_user_ints).values_list('heading', flat=True)
                )
                employee_data = {
                    'id':               emp.id,
                    'name':             emp.name,
                    'job_title':        emp.job_title,
                    'job_description':  emp.job_description,
                    'position':         emp.position,
                    'integration_names': integration_names,
                    'tool_prefixes':    get_tool_prefixes(integration_names),
                }
            except Exception:
                # If employee lookup fails for any reason, fall back to generic
                employee_data = None

        reply = run_agent(history, user_message, platform_keys, employee_data)
        return JsonResponse({'reply': reply})

    except Exception as e:
        return JsonResponse({'error': str(e)[:300]}, status=500)



@api_view(["POST"])
@permission_classes([IsAuthenticated])
def team_agent_reply(request, chat_key):
    """
    POST {
        message: str,
        history: [{role, content}...],
        mode: "mention" | "autonomous",
        mentioned_employee_ids: [1, 2, ...],   # only in mention mode
        team_id: int
    }
    Returns {
        messages: [
            {sender, sender_name, sender_type, text, is_verbose, ...},
            ...
        ]
    }
    """
    try:
        body = json.loads(request.body)
        user_message = body.get("message", "").strip()
        history = body.get("history", [])
        mode = body.get("mode", "mention")
        team_id = body.get("team_id")
        mentioned_ids = body.get("mentioned_employee_ids", [])

        if not user_message:
            return JsonResponse({"error": "message is required"}, status=400)
        if not team_id:
            return JsonResponse({"error": "team_id is required"}, status=400)

        # Build platform_keys from AccountIntegration table (per-account keys)
        from integrations.models import AccountIntegration as AcctInt
        profile = getattr(request.user, "profile", None)
        if profile:
            platform_keys = {
                ai.key_env_name: ai.api_key
                for ai in AcctInt.objects.filter(profile=profile).select_related('integration')
            }
        else:
            platform_keys = {}

        user_dir = CHAT_DIR / f"user_{request.user.id}_{''.join(c for c in request.user.username if c.isalnum() or c in ('_','-'))}"
        user_dir.mkdir(parents=True, exist_ok=True)
        platform_keys["USER_CHAT_DIR"] = str(user_dir)

        # Fetch team from DB
        from integrations.models import AITeam, AIEmployee
        from django.conf import settings as django_settings

        try:
            team_obj = AITeam.objects.prefetch_related(
                "members__integrations", "team_lead__integrations"
            ).get(id=team_id, profile=profile)
        except AITeam.DoesNotExist:
            return JsonResponse({"error": "Team not found"}, status=404)

        # Build base URL for photo URLs
        base_url = request.build_absolute_uri("/").rstrip("/")
        from integrations.models import UserIntegration
        active_user_ints = set(UserIntegration.objects.filter(profile=profile, status='active').values_list('integration_id', flat=True))

        def employee_to_dict(emp):
            integration_names = list(emp.integrations.filter(id__in=active_user_ints).values_list("heading", flat=True))
            tool_prefixes = get_tool_prefixes(integration_names)
            photo_url = (base_url + emp.photo.url) if emp.photo else None
            return {
                "id": emp.id,
                "name": emp.name,
                "job_title": emp.job_title,
                "job_description": emp.job_description,
                "position": emp.position,
                "ai_model": emp.ai_model,
                "photo_url": photo_url,
                "integration_names": integration_names,
                "tool_prefixes": tool_prefixes,
            }

        all_members = [employee_to_dict(m) for m in team_obj.members.all()]
        team_lead_dict = employee_to_dict(team_obj.team_lead) if team_obj.team_lead else None
        team_dict = {
            "id": team_obj.id,
            "name": team_obj.name,
            "goal": team_obj.goal,
        }

        if mode == "mention":
            # Filter to only the mentioned employees
            if not mentioned_ids:
                # No mentions — if TL exists, route to autonomous mode instead
                if team_lead_dict:
                    result_messages = run_team_autonomous_mode(
                        history=history,
                        user_message=user_message,
                        team=team_dict,
                        team_members=all_members,
                        team_lead=team_lead_dict,
                        platform_keys=platform_keys,
                    )
                else:
                    return JsonResponse(
                        {"error": "No @mentions and no Team Lead configured."},
                        status=400,
                    )
            else:
                mentioned_employees = [
                    m for m in all_members if m["id"] in mentioned_ids
                ]
                # Also include TL if mentioned
                if team_lead_dict and team_lead_dict["id"] in mentioned_ids:
                    # If TL is mentioned, use autonomous mode
                    result_messages = run_team_autonomous_mode(
                        history=history,
                        user_message=user_message,
                        team=team_dict,
                        team_members=all_members,
                        team_lead=team_lead_dict,
                        platform_keys=platform_keys,
                    )
                else:
                    result_messages = run_team_mention_mode(
                        history=history,
                        user_message=user_message,
                        mentioned_employees=mentioned_employees,
                        platform_keys=platform_keys,
                    )
        else:
            # Autonomous mode
            result_messages = run_team_autonomous_mode(
                history=history,
                user_message=user_message,
                team=team_dict,
                team_members=all_members,
                team_lead=team_lead_dict,
                platform_keys=platform_keys,
            )

        return JsonResponse({"messages": result_messages}, safe=False)

    except Exception as e:
        import traceback
        return JsonResponse({"error": str(e)[:300], "trace": traceback.format_exc()[-500:]}, status=500)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def social_posts(request):
    """
    Returns the list of social media posts (instant and scheduled)
    from the user's social_posts.json file.
    """
    user_dir = CHAT_DIR / f"user_{request.user.id}_{''.join(c for c in request.user.username if c.isalnum() or c in ('_','-'))}"
    posts_file = user_dir / "social_posts.json"
    
    if not posts_file.exists():
        return JsonResponse([], safe=False)
        
    try:
        with open(posts_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return JsonResponse(data, safe=False)
    except Exception as e:
        return JsonResponse({"error": "Failed to read social posts", "details": str(e)}, status=500)