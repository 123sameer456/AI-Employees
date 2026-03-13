"""
Threads API Direct Test
========================
Tests Threads API directly using requests library.
Run: python test_threads.py

Checks:
  1. .env loading
  2. Token validity
  3. Profile fetch
  4. Text post
  5. Image post (optional)
"""

import os
import sys
import requests
from dotenv import load_dotenv, find_dotenv

# ── Load .env ─────────────────────────────────────────────────────────────────
dotenv_path = find_dotenv(usecwd=False, raise_error_if_not_found=False)
if dotenv_path:
    load_dotenv(dotenv_path)
    print(f"✓ Loaded .env from: {dotenv_path}")
else:
    print("✗ ERROR: .env file not found!")
    sys.exit(1)

TOKEN   = os.environ.get("THREAD_ACCESS_TOKEN", "")
USER_ID = os.environ.get("THREAD_APP_ID", "")
BASE    = "https://graph.threads.net/v1.0"

print(f"\n{'='*55}")
print("  Threads API Direct Test")
print(f"{'='*55}")
print(f"  TOKEN   : {TOKEN[:25]}..." if TOKEN else "  TOKEN   : ✗ NOT SET")
print(f"  USER_ID : {USER_ID}" if USER_ID else "  USER_ID  : ✗ NOT SET")

if not TOKEN or not USER_ID:
    print("\n✗ Missing credentials. Run threads_get_token.py first.")
    sys.exit(1)


# ── TEST 1: Profile ───────────────────────────────────────────────────────────
print(f"\n{'─'*55}")
print("TEST 1: Fetch Profile")
print(f"{'─'*55}")

resp = requests.get(f"{BASE}/{USER_ID}", params={
    "fields":       "id,username,name,threads_biography",
    "access_token": TOKEN,
})
data = resp.json()

if "error" in data:
    print(f"✗ FAILED: {data['error']['message']}")
    print(f"  Code: {data['error']['code']}")
    print(f"  Type: {data['error']['type']}")
    sys.exit(1)
else:
    print(f"✓ Profile fetched successfully!")
    print(f"  Username : @{data.get('username', '')}")
    print(f"  Name     : {data.get('name', '')}")
    print(f"  Bio      : {data.get('threads_biography', '')[:60]}")


# ── TEST 2: Create Text Container ─────────────────────────────────────────────
print(f"\n{'─'*55}")
print("TEST 2: Create Text Post Container")
print(f"{'─'*55}")

test_text = "🌙 Ramadan Kareem 2026! This is a test post from the API."

resp = requests.post(f"{BASE}/{USER_ID}/threads", params={
    "media_type":   "TEXT",
    "text":         test_text,
    "access_token": TOKEN,
})
data = resp.json()

if "error" in data:
    print(f"✗ FAILED: {data['error']['message']}")
    print(f"  Code: {data['error']['code']}")
    print(f"  Type: {data['error']['type']}")
    print(f"\n  Full response: {data}")
    sys.exit(1)

container_id = data.get("id", "")
print(f"✓ Container created!")
print(f"  Container ID: {container_id}")


# ── TEST 3: Publish ───────────────────────────────────────────────────────────
print(f"\n{'─'*55}")
print("TEST 3: Publish Post")
print(f"{'─'*55}")

resp = requests.post(f"{BASE}/{USER_ID}/threads_publish", params={
    "creation_id":  container_id,
    "access_token": TOKEN,
})
data = resp.json()

if "error" in data:
    print(f"✗ FAILED: {data['error']['message']}")
    print(f"  Code: {data['error']['code']}")
    print(f"  Type: {data['error']['type']}")
    print(f"\n  Full response: {data}")
    sys.exit(1)

post_id = data.get("id", "")
print(f"✓ Post published successfully!")
print(f"  Post ID: {post_id}")
print(f"  Text: {test_text}")


# ── TEST 4: Image Post (optional) ─────────────────────────────────────────────
print(f"\n{'─'*55}")
print("TEST 4: Image Post (optional — press Enter to skip)")
print(f"{'─'*55}")

image_url = input("  Enter a direct image URL (or press Enter to skip): ").strip()

if image_url:
    resp = requests.post(f"{BASE}/{USER_ID}/threads", params={
        "media_type":   "IMAGE",
        "image_url":    image_url,
        "text":         "🌙 Ramadan Kareem 2026! Test image post.",
        "access_token": TOKEN,
    })
    data = resp.json()

    if "error" in data:
        print(f"✗ Image container FAILED: {data['error']['message']}")
        print(f"  This usually means the image URL is not publicly accessible.")
    else:
        img_container_id = data.get("id", "")
        print(f"✓ Image container created: {img_container_id}")

        resp2 = requests.post(f"{BASE}/{USER_ID}/threads_publish", params={
            "creation_id":  img_container_id,
            "access_token": TOKEN,
        })
        data2 = resp2.json()
        if "error" in data2:
            print(f"✗ Image publish FAILED: {data2['error']['message']}")
        else:
            print(f"✓ Image post published! Post ID: {data2.get('id', '')}")
else:
    print("  Skipped.")


# ── SUMMARY ───────────────────────────────────────────────────────────────────
print(f"\n{'='*55}")
print("  ALL TESTS PASSED ✓")
print(f"{'='*55}")
print(f"  Threads API is working correctly.")
print(f"  Text post ID: {post_id}")
print(f"\n  Check your Threads profile to see the test post.")
print(f"  You can delete it manually if needed.\n")