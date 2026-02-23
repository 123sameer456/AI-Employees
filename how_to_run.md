## Running the Project — Step by Step

### 1. Prerequisites (install if you don't have them)
- **Python**: https://python.org/downloads → check "Add to PATH"
- **Node.js**: https://nodejs.org → download LTS version

Verify in terminal:
```bash
python --version    # should show 3.10+
node --version      # should show 18+
pip --version
npm --version
```

---

### 2. Extract the ZIP
Unzip `integration-manager.zip` anywhere, e.g. your Desktop.

---

### 3. Run Django Backend

Open **Terminal 1** and run these one by one:

```bash
# Go into backend folder
cd integration-manager/backend

# Create virtual environment
python -m venv venv

# Activate it — pick your OS:
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac / Linux

# Install packages
pip install -r requirements.txt

# Create database tables
python manage.py makemigrations integrations
python manage.py migrate

# Create your admin account
python manage.py createsuperuser
# It will ask: username, email (can skip), password

# Start the server
python manage.py runserver
```

✅ You'll see: `Starting development server at http://127.0.0.1:8000/`  
**Leave this terminal open.**

---

### 4. Run React Frontend

Open **Terminal 2** (new window, keep Terminal 1 running):

```bash
# Go into frontend folder
cd integration-manager/frontend

# Install packages (takes 1-2 mins first time)
npm install

# Start React
npm start
```

✅ Browser opens automatically at `http://localhost:3000`  
**Leave this terminal open too.**

---

### 5. Add Test Data (so you see cards)

1. Go to **http://127.0.0.1:8000/admin/**
2. Login with the superuser you created
3. Click **Integrations → Add Integration**
4. Fill in Heading, Description, set Status to **enable** or **active**
5. Save → go back to **http://localhost:3000** and see the cards appear

---

### Both terminals must stay running while you use the app

| What | URL |
|------|-----|
| React App (users) | http://localhost:3000 |
| Django Admin | http://127.0.0.1:8000/admin/ |
| API Browser | http://127.0.0.1:8000/api/v1/integrations/ |

---

### Common Errors & Fixes

**`python: command not found`** → try `python3` instead of `python`

**`pip: command not found`** → try `pip3`

**`npm: command not found`** → reinstall Node.js from nodejs.org

**CORS error in browser** → make sure Django is running on port 8000 (not a different port)

**Admin panel says "forbidden"** → log in at http://127.0.0.1:8000/admin/ first, then use the React admin panel