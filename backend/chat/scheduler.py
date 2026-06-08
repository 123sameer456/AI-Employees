import os
import json
import time
import threading
import datetime
from pathlib import Path
from django.conf import settings
from unittest.mock import patch

def process_scheduled_posts():
    try:
        from integrations.models import AccountIntegration
        from django.contrib.auth.models import User
        
        import sys
        mcp_dir = os.path.join(settings.BASE_DIR, 'mcp_playground')
        if mcp_dir not in sys.path:
            sys.path.insert(0, mcp_dir)
        from mcp_playground import server
        
        chat_dir = Path(settings.BASE_DIR) / 'chatting'
        if not chat_dir.exists():
            return
            
        for user_dir in chat_dir.glob('user_*'):
            posts_file = user_dir / 'social_posts.json'
            if not posts_file.exists():
                continue
                
            try:
                parts = user_dir.name.split('_')
                user_id = int(parts[1])
            except (IndexError, ValueError):
                continue
                
            try:
                user = User.objects.get(id=user_id)
                profile = user.profile
            except Exception:
                continue
                
            platform_keys = {
                ai.key_env_name: ai.api_key
                for ai in AccountIntegration.objects.filter(profile=profile).select_related('integration')
            }
            platform_keys["SKIP_SOCIAL_LOGGING"] = "1"
            platform_keys["USER_CHAT_DIR"] = str(user_dir)
            
            try:
                with open(posts_file, 'r', encoding='utf-8') as f:
                    posts = json.load(f)
            except Exception:
                continue
                
            updated = False
            now = datetime.datetime.now()
            
            with patch.dict(os.environ, platform_keys):
                for post in posts:
                    if post.get('status') == 'scheduled':
                        date_str = post.get('schedule_date')
                        time_str = post.get('schedule_time')
                        if not date_str or not time_str:
                            continue
                            
                        try:
                            dt = datetime.datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %I:%M %p")
                        except Exception:
                            continue
                            
                        if dt <= now:
                            platform = post.get('platform', '').lower()
                            content = post.get('content', '')
                            
                            try:
                                if platform == 'facebook':
                                    server.fb_create_post(content)
                                elif platform == 'linkedin':
                                    server.linkedin_create_post(content)
                                elif platform == 'threads':
                                    server.threads_post_text(content)
                                # Instagram requires photo/video URLs which our simple text scheduler doesn't handle yet,
                                # but we can skip it or try to implement it if needed.
                                
                                post['status'] = 'posted'
                                post['posted_at'] = now.isoformat()
                                updated = True
                            except Exception as e:
                                post['status'] = 'failed'
                                post['error'] = str(e)
                                updated = True
                                
            if updated:
                try:
                    with open(posts_file, 'w', encoding='utf-8') as f:
                        json.dump(posts, f, indent=2, ensure_ascii=False)
                except Exception:
                    pass
    except Exception as e:
        print(f"Scheduler core error: {e}")

def run_scheduler_loop():
    while True:
        try:
            process_scheduled_posts()
        except Exception as e:
            pass
        time.sleep(60)

def start_scheduler():
    thread = threading.Thread(target=run_scheduler_loop, daemon=True)
    thread.start()
