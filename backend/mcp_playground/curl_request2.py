import requests

# ── YOUR CREDENTIALS ──────────────────────────────────────────────────────────
PAGE_TOKEN           = "EAANWhOcJ0qUBQyRTWa7aKqS7AEB6Y8vs8DRfJKEw1E5ZATOut53OQpKueyIOL7QGuVxxSIsGjeYVx92wVVNl2ttEo4kGkjHe7H7av2lYNLMBH9BaslQZBQqqIZAZCtHvNpfMcSjg5yDZBbKXOGNECjfotzdXFDgyDOVJ2iWsQ6ZBZCNZBYhuKZB30Rpbq2GxmcVXg"
        # META_PAGE_TOKEN
PAGE_ID              = "101094084809838"                # META_PAGE_ID
INSTAGRAM_ACCOUNT_ID = "17841406791304610"  # INSTAGRAM_ACCOUNT_ID
BASE                 = "https://graph.facebook.com/v19.0"

# ── TEST 1: Get Page Info ─────────────────────────────────────────────────────
print("=" * 50)
print("TEST 1 — Facebook Page Info")
print("=" * 50)
r = requests.get(f"{BASE}/{PAGE_ID}", params={
    "fields":       "id,name,fan_count,followers_count",
    "access_token": PAGE_TOKEN,
})
print(r.json())

# ── TEST 2: Post to Facebook Page ─────────────────────────────────────────────
print("\n" + "=" * 50)
print("TEST 2 — Facebook Post")
print("=" * 50)
r = requests.post(f"{BASE}/{PAGE_ID}/feed", data={
    "message":      "Test post from AI Agent 🤖 — please ignore",
    "access_token": PAGE_TOKEN,
})
result = r.json()
print(result)
FB_POST_ID = result.get("id", "")
print(f"Post ID: {FB_POST_ID}")

# ── TEST 3: Get Instagram Profile ─────────────────────────────────────────────
print("\n" + "=" * 50)
print("TEST 3 — Instagram Profile")
print("=" * 50)
r = requests.get(f"{BASE}/{INSTAGRAM_ACCOUNT_ID}", params={
    "fields":       "id,name,username,followers_count,media_count",
    "access_token": PAGE_TOKEN,
})
print(r.json())

# ── TEST 4: Post to Instagram (needs public image URL) ────────────────────────
print("\n" + "=" * 50)
print("TEST 4 — Instagram Post")
print("=" * 50)
IMAGE_URL = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/280px-PNG_transparency_demonstration_1.png"

# Step 4a: Create container
r = requests.post(f"{BASE}/{INSTAGRAM_ACCOUNT_ID}/media", data={
    "image_url":    IMAGE_URL,
    "caption":      "Test post from AI Agent 🤖 — please ignore",
    "access_token": PAGE_TOKEN,
})
container = r.json()
print(f"Container: {container}")
container_id = container.get("id", "")

# Step 4b: Publish
if container_id:
    r = requests.post(f"{BASE}/{INSTAGRAM_ACCOUNT_ID}/media_publish", data={
        "creation_id":  container_id,
        "access_token": PAGE_TOKEN,
    })
    print(f"Published: {r.json()}")
else:
    print("❌ Container creation failed — cannot publish")

# ── SUMMARY ───────────────────────────────────────────────────────────────────
print("\n" + "=" * 50)
print("SUMMARY")
print("=" * 50)
print("If TEST 1 shows your page name     → ✅ Page token works")
print("If TEST 2 shows a post ID          → ✅ Facebook posting works")
print("If TEST 3 shows your IG username   → ✅ Instagram token works")
print("If TEST 4 shows a media ID         → ✅ Instagram posting works")
print("Any 'error' dict                   → ❌ Permission issue — paste error here")