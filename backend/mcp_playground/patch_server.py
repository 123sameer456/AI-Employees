import os
import re

SERVER_PY = r"c:\Users\Sameer Khanzada\Documents\GitHub\AI-Employees\backend\mcp_playground\server.py"

with open(SERVER_PY, "r", encoding="utf-8") as f:
    content = f.read()

# Helper block to inject at the end
HELPER_CODE = """
# ── SCHEDULING & TRACKING ──────────────────────────────────────────────────────

def _log_social_post(platform: str, content: str, status: str, schedule_date: str = None, schedule_time: str = None):
    import os, json, datetime
    user_chat_dir = os.environ.get("USER_CHAT_DIR")
    if not user_chat_dir:
        return
    posts_file = os.path.join(user_chat_dir, "social_posts.json")
    posts = []
    if os.path.exists(posts_file):
        try:
            with open(posts_file, "r", encoding="utf-8") as f:
                posts = json.load(f)
        except Exception:
            pass
    
    if not schedule_date:
        now = datetime.datetime.now()
        schedule_date = now.strftime("%Y-%m-%d")
        schedule_time = now.strftime("%I:%M %p")
        
    posts.append({
        "platform": platform,
        "content": content,
        "status": status,
        "schedule_date": schedule_date,
        "schedule_time": schedule_time,
        "created_at": datetime.datetime.now().isoformat()
    })
    
    try:
        with open(posts_file, "w", encoding="utf-8") as f:
            json.dump(posts, f, indent=2, ensure_ascii=False)
    except Exception:
        pass

@mcp.tool()
def schedule_social_media_post(platform: str, text: str, schedule_date: str, schedule_time: str) -> str:
    \"\"\"
    Schedule a social media post for a future date (up to 7 days).
    platform: 'facebook', 'instagram', 'linkedin', 'threads', 'youtube'
    text: the post content
    schedule_date: 'YYYY-MM-DD'
    schedule_time: 'HH:MM AM/PM'
    \"\"\"
    import datetime
    try:
        dt = datetime.datetime.strptime(f"{schedule_date} {schedule_time}", "%Y-%m-%d %I:%M %p")
        if dt < datetime.datetime.now():
            return f"Error: Cannot schedule in the past."
        if dt > datetime.datetime.now() + datetime.timedelta(days=7):
            return f"Error: Cannot schedule more than 7 days in advance."
    except Exception as e:
        return f"Error parsing date/time: {str(e)}"
        
    _log_social_post(platform, text, "scheduled", schedule_date, schedule_time)
    return f"Successfully scheduled post on {platform} for {schedule_date} at {schedule_time}."
"""

if "_log_social_post" not in content:
    content += "\n" + HELPER_CODE

# List of patches (regex pattern, replacement)
patches = [
    # fb_create_post
    (r'(def fb_create_post\(.*?\):.*?)(return _meta_post\(f"\{META_PAGE_ID\}/feed", data\))',
     r'\1res = _meta_post(f"{META_PAGE_ID}/feed", data)\n    if "id" in res:\n        _log_social_post("facebook", message, "posted")\n    return res'),
    
    # ig_create_photo_post
    (r'(def ig_create_photo_post\(.*?\):.*?)(return _meta_post\(f"\{ig_user_id\}/media_publish", \{"creation_id": container_id\}\))',
     r'\1res = _meta_post(f"{ig_user_id}/media_publish", {"creation_id": container_id})\n    if "id" in res:\n        _log_social_post("instagram", caption, "posted")\n    return res'),
    
    # ig_create_video_post
    (r'(def ig_create_video_post\(.*?\):.*?)(return _meta_post\(f"\{ig_user_id\}/media_publish", \{"creation_id": container_id\}\))',
     r'\1res = _meta_post(f"{ig_user_id}/media_publish", {"creation_id": container_id})\n    if "id" in res:\n        _log_social_post("instagram", caption, "posted")\n    return res'),
    
    # threads_post_text
    (r'(def threads_post_text\(.*?\):.*?)(return \{\n\s*"published": True,\n\s*"post_id":   result\.get\("id", ""\),\n\s*"text":      text,\n\s*\})',
     r'\1_log_social_post("threads", text, "posted")\n    return {\n        "published": True,\n        "post_id":   result.get("id", ""),\n        "text":      text,\n    }'),
     
    # threads_post_image
    (r'(def threads_post_image\(.*?\):.*?)(return \{\n\s*"published": True,\n\s*"post_id":   result\.get\("id", ""\),\n\s*"text":      text,\n\s*"image_url": image_url,\n\s*\})',
     r'\1_log_social_post("threads", text, "posted")\n    return {\n        "published": True,\n        "post_id":   result.get("id", ""),\n        "text":      text,\n        "image_url": image_url,\n    }'),
     
    # threads_post_video
    (r'(def threads_post_video\(.*?\):.*?)(return \{\n\s*"published": True,\n\s*"post_id":   result\.get\("id", ""\),\n\s*"text":      text,\n\s*"video_url": video_url,\n\s*\})',
     r'\1_log_social_post("threads", text, "posted")\n    return {\n        "published": True,\n        "post_id":   result.get("id", ""),\n        "text":      text,\n        "video_url": video_url,\n    }'),
     
    # threads_post_carousel
    (r'(def threads_post_carousel\(.*?\):.*?)(return \{\n\s*"published":   True,\n\s*"post_id":     result\.get\("id", ""\),\n\s*"text":        text,\n\s*"item_count":  len\(child_ids\),\n\s*\})',
     r'\1_log_social_post("threads", text, "posted")\n    return {\n        "published":   True,\n        "post_id":     result.get("id", ""),\n        "text":        text,\n        "item_count":  len(child_ids),\n    }'),

    # linkedin_create_post
    (r'(def linkedin_create_post\(.*?\):.*?)(return \{\n\s*"created":    True,\n\s*"post_id":    post_id,)',
     r'\1_log_social_post("linkedin", text, "posted")\n    return {\n        "created":    True,\n        "post_id":    post_id,'),
     
    # linkedin_create_post_with_link
    (r'(def linkedin_create_post_with_link\(.*?\):.*?)(return \{\n\s*"created":      True,\n\s*"post_id":      post_id,)',
     r'\1_log_social_post("linkedin", text, "posted")\n    return {\n        "created":      True,\n        "post_id":      post_id,'),
     
    # linkedin_post_as_company
    (r'(def linkedin_post_as_company\(.*?\):.*?)(return \{\n\s*"created":      True,\n\s*"post_id":      post_id,)',
     r'\1_log_social_post("linkedin", text, "posted")\n    return {\n        "created":      True,\n        "post_id":      post_id,')
]

for pat, rep in patches:
    content = re.sub(pat, rep, content, flags=re.DOTALL)

with open(SERVER_PY, "w", encoding="utf-8") as f:
    f.write(content)
print("Patched server.py successfully!")
