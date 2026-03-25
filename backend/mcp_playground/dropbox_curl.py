"""
Dropbox OAuth — generates a refresh token that never expires.
Works with both personal and team/business accounts.

Run: python dropbox_auth.py
"""

import os
import sys
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv(usecwd=True), override=True)

APP_KEY    = os.environ.get("DROPBOX_APP_KEY", "").strip()
APP_SECRET = os.environ.get("DROPBOX_APP_SECRET", "").strip()

if not APP_KEY or not APP_SECRET:
    print("ERROR: DROPBOX_APP_KEY and DROPBOX_APP_SECRET must be set in .env")
    print("Get them from: https://www.dropbox.com/developers/apps → your app → Settings tab")
    sys.exit(1)

try:
    from dropbox import DropboxOAuth2FlowNoRedirect
except ImportError:
    print("ERROR: Run: pip install dropbox")
    sys.exit(1)

print("=== Dropbox OAuth Setup ===\n")

auth_flow = DropboxOAuth2FlowNoRedirect(
    consumer_key=APP_KEY,
    consumer_secret=APP_SECRET,
    token_access_type="offline",   # offline = refresh token, never expires
)

auth_url = auth_flow.start()

print("Step 1 — Open this URL in your browser:")
print(f"\n  {auth_url}\n")
print("Step 2 — Click 'Allow' (even on team accounts this works)")
print("Step 3 — Copy the authorization code shown\n")

auth_code = input("Paste the authorization code here: ").strip()

try:
    result = auth_flow.finish(auth_code)
except Exception as e:
    print(f"\nERROR: {e}")
    print("Make sure you copied the full code and try again.")
    sys.exit(1)

print("\n=== SUCCESS ===")
print(f"Account: {result.account_id}")
print(f"\nAdd these to your .env file:\n")
print(f"DROPBOX_REFRESH_TOKEN={result.refresh_token}")
print(f"DROPBOX_APP_KEY={APP_KEY}")
print(f"DROPBOX_APP_SECRET={APP_SECRET}")
print(f"\nAlso REMOVE or keep DROPBOX_ACCESS_TOKEN — it won't be used once refresh token is set.")

# Auto-test the refresh token
print("\n=== Testing refresh token ===")
try:
    import dropbox
    dbx     = dropbox.Dropbox(
        oauth2_refresh_token=result.refresh_token,
        app_key=APP_KEY,
        app_secret=APP_SECRET,
    )
    account = dbx.users_get_current_account()
    print(f"Connected as: {account.name.display_name} ({account.email})")

    files   = dbx.files_list_folder("")
    print(f"Root folder has {len(files.entries)} items")
    print("\nAll working! Update your .env with the values above and restart client.py")
except Exception as e:
    print(f"Test failed: {e}")