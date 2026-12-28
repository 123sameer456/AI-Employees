import requests

# ── PLACEHOLDERS — replace these ─────────────────────────────────────────────



PAGE_ID     = ""
USER_TOKEN  = ""   # your long-lived USER token


# Test post
r = requests.post(f"https://graph.facebook.com/v19.0/{PAGE_ID}/feed", data={
    "message":      "Test post from AI Agent ✅ — please ignore",
    "access_token": PAGE_TOKEN,
})
print(r.json())