import requests

# ── PLACEHOLDERS — replace these ─────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
import requests


import requests

PAGE_ID     = "101094084809838"
USER_TOKEN  = "EAANWhOcJ0qUBQyRTWa7aKqS7AEB6Y8vs8DRfJKEw1E5ZATOut53OQpKueyIOL7QGuVxxSIsGjeYVx92wVVNl2ttEo4kGkjHe7H7av2lYNLMBH9BaslQZBQqqIZAZCtHvNpfMcSjg5yDZBbKXOGNECjfotzdXFDgyDOVJ2iWsQ6ZBZCNZBYhuKZB30Rpbq2GxmcVXg"   # your long-lived USER token
import requests

import requests

PAGE_ID    = "101094084809838"
PAGE_TOKEN = "EAANWhOcJ0qUBQyaLJt6bupHmzZCUPZCZC1wADXt6ECcee5Qtwj8pxknwFpvXOwEj6rHYTP8Aoq8ZBwKYHn6pbyEzHt3pRno3aQfSFAH6JvUJtqRlBjq9uzsDNrXeLMZBspj63eAA6gIRafukYZCVZCXqV4H4g2tpBjiTfz405lI8zZBmdqURWxfCZCrt34nTpJLl5eCEZD"

# Test post
r = requests.post(f"https://graph.facebook.com/v19.0/{PAGE_ID}/feed", data={
    "message":      "Test post from AI Agent ✅ — please ignore",
    "access_token": PAGE_TOKEN,
})
print(r.json())