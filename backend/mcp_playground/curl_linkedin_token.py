"""
LinkedIn OAuth2 — run this ONCE to generate tokens\linkedin_token.json

Steps:
  1. pip install requests python-dotenv
  2. Make sure .env has LINKEDIN_CLIENT_ID and LINKEDIN_PRIMARY_CLIENT_SECRET
  3. Run: python linkedin_auth.py
  4. Browser will open → log in → authorize → token saved automatically
"""

import os
import json
import time
import secrets
import webbrowser
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID     = os.environ["LINKEDIN_CLIENT_ID"]
CLIENT_SECRET = os.environ["LINKEDIN_PRIMARY_CLIENT_SECRET"]
REDIRECT_URI  = "http://localhost:8080"
TOKEN_FILE    = r"tokens\linkedin_token.json"

SCOPES = [
    "openid",
    "profile",
    "email",
    "w_member_social",
]

# ── Step 1: Build authorization URL ──────────────────────────────────────────
state = secrets.token_urlsafe(16)
params = {
    "response_type": "code",
    "client_id":     CLIENT_ID,
    "redirect_uri":  REDIRECT_URI,
    "scope":         " ".join(SCOPES),
    "state":         state,
}
auth_url = "https://www.linkedin.com/oauth/v2/authorization?" + urllib.parse.urlencode(params)

# ── Step 2: Open browser and catch the callback ───────────────────────────────
auth_code = None

class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global auth_code
        parsed   = urllib.parse.urlparse(self.path)
        qs       = urllib.parse.parse_qs(parsed.query)
        returned = qs.get("state", [None])[0]

        if returned != state:
            self.send_response(400)
            self.end_headers()
            self.wfile.write("State mismatch — possible CSRF. Please try again.")
            return

        auth_code = qs.get("code", [None])[0]
        self.send_response(200)
        self.end_headers()
        self.wfile.write("""
            <html><body style='font-family:sans-serif;text-align:center;padding:60px'>
            <h2>&#10003; LinkedIn Authorization Successful!</h2>
            <p>You can close this tab and return to your terminal.</p>
            </body></html>
        """)

    def log_message(self, format, *args):
        pass  # suppress server logs

print(f"Opening browser for LinkedIn authorization...")
webbrowser.open(auth_url)

server = HTTPServer(("localhost", 8080), CallbackHandler)
server.handle_request()  # handle exactly one request then stop

if not auth_code:
    print("ERROR: No authorization code received.")
    exit(1)

# ── Step 3: Exchange code for access token ────────────────────────────────────
print("Exchanging code for access token...")
resp = requests.post(
    "https://www.linkedin.com/oauth/v2/accessToken",
    data={
        "grant_type":    "authorization_code",
        "code":          auth_code,
        "redirect_uri":  REDIRECT_URI,
        "client_id":     CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    },
    headers={"Content-Type": "application/x-www-form-urlencoded"},
)

if resp.status_code != 200:
    print(f"ERROR: Token exchange failed: {resp.status_code} {resp.text}")
    exit(1)

token_data = resp.json()
token_data["obtained_at"] = int(time.time())

os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
with open(TOKEN_FILE, "w") as f:
    json.dump(token_data, f, indent=2)

expires_in = token_data.get("expires_in", 0)
print(f"\n✓ Token saved to {TOKEN_FILE}")
print(f"✓ Expires in: {expires_in // 86400} days")
print(f"✓ Scopes: {token_data.get('scope', '')}")
print("\nYou can now run client.py")