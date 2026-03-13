"""
Threads Long-Lived Token Generator
====================================
Run this script ONCE to exchange your short-lived token for a long-lived one (60 days).

Usage:
    python threads_get_token.py

It will:
    1. Read your short-lived token + app credentials from .env
    2. Exchange it for a long-lived token (valid 60 days)
    3. Fetch your Threads User ID
    4. Print the updated .env values to paste in
"""

import urllib.request
import urllib.parse
import json
import os

# ── Load .env manually (no dotenv required) ───────────────────────────────────
def load_env(path=".env"):
    if not os.path.exists(path):
        print(f"ERROR: .env file not found at {path}")
        return {}
    values = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            values[key.strip()] = val.strip().strip('"').strip("'")
    return values


def exchange_token(short_token: str, app_id: str, app_secret: str) -> str:
    """Exchange short-lived token for long-lived token (60 days)."""
    params = urllib.parse.urlencode({
        "grant_type":        "th_exchange_token",
        "client_secret":     app_secret,
        "access_token":      short_token,
    })
    url = f"https://graph.threads.net/access_token?{params}"
    print(f"\n→ Exchanging token...")
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read())

    if "access_token" not in data:
        print(f"\nERROR: {data}")
        raise ValueError("Token exchange failed — check your short-lived token and app credentials.")

    print(f"  Token type:  {data.get('token_type', 'bearer')}")
    print(f"  Expires in:  {data.get('expires_in', 'unknown')} seconds (~60 days)")
    return data["access_token"]


def get_user_id(token: str) -> str:
    """Fetch the Threads User ID for the authenticated user."""
    params = urllib.parse.urlencode({
        "fields":       "id,username,name",
        "access_token": token,
    })
    url = f"https://graph.threads.net/v1.0/me?{params}"
    print(f"\n→ Fetching Threads User ID...")
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read())

    if "id" not in data:
        print(f"\nERROR: {data}")
        raise ValueError("Could not fetch user ID.")

    print(f"  User ID:   {data['id']}")
    print(f"  Username:  @{data.get('username', '')}")
    print(f"  Name:      {data.get('name', '')}")
    return data["id"]


def update_env(path: str, updates: dict):
    """Update specific keys in the .env file."""
    with open(path) as f:
        lines = f.readlines()

    updated_keys = set()
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            new_lines.append(line)
            continue
        key = stripped.split("=")[0].strip()
        if key in updates:
            new_lines.append(f"{key}={updates[key]}\n")
            updated_keys.add(key)
        else:
            new_lines.append(line)

    # Add any keys that weren't already in the file
    for key, val in updates.items():
        if key not in updated_keys:
            new_lines.append(f"{key}={val}\n")

    with open(path, "w") as f:
        f.writelines(new_lines)


# ── MAIN ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Search for .env starting from script location upward (up to 6 levels)
    ENV_FILE = None
    current  = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        candidate = os.path.join(current, ".env")
        if os.path.exists(candidate):
            ENV_FILE = candidate
            break
        parent = os.path.dirname(current)
        if parent == current:   # reached filesystem root
            break
        current = parent

    if not ENV_FILE:
        print("ERROR: Could not find .env file in any parent directory.")
        print("Searched from:", os.path.dirname(os.path.abspath(__file__)))
        print("Tip: Make sure your .env file exists and contains THREAD_ACCESS_TOKEN")
        exit(1)

    print(f"  Found .env at: {ENV_FILE}")
    env = load_env(ENV_FILE)

    short_token = env.get("THREAD_ACCESS_TOKEN", "")
    app_id      = env.get("THREAD_APP_ID", "")
    app_secret  = env.get("THREAD_APP_SECRET", "")

    if not short_token:
        print("ERROR: THREAD_ACCESS_TOKEN not found in .env")
        exit(1)
    if not app_id or not app_secret:
        print("ERROR: THREAD_APP_ID or THREAD_APP_SECRET not found in .env")
        exit(1)

    print("=" * 55)
    print("  Threads Long-Lived Token Generator")
    print("=" * 55)
    print(f"  App ID:  {app_id}")
    print(f"  Token:   {short_token[:20]}...")

    try:
        long_token = exchange_token(short_token, app_id, app_secret)
        user_id    = get_user_id(long_token)

        # Update .env file
        update_env(ENV_FILE, {
            "THREAD_ACCESS_TOKEN": long_token,
            "THREAD_USER_ID":      user_id,
        })

        print("\n" + "=" * 55)
        print("  ✓ SUCCESS — .env updated automatically!")
        print("=" * 55)
        print(f"\n  THREAD_ACCESS_TOKEN = {long_token[:30]}...")
        print(f"  THREAD_USER_ID      = {user_id}")
        print(f"\n  Token valid for ~60 days.")
        print(f"  Re-run this script before it expires to refresh.\n")

    except Exception as e:
        print(f"\n✗ Failed: {e}")
        print("\nCommon causes:")
        print("  - Short-lived token already expired (they last ~1 hour)")
        print("  - Wrong app secret")
        print("  - Token was not generated with the correct scopes")
        print("\nFix: Go to Meta Developer → Graph API Explorer")
        print("     Generate a fresh User Token with all threads_* scopes")
        print("     Paste it as THREAD_ACCESS_TOKEN in .env and re-run.")