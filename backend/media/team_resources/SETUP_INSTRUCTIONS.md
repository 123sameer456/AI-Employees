# Integration Manager — Full Setup Instructions

## 🎨 Color Palette (Save for Future Reference)

| Name | Hex | Usage |
|------|-----|-------|
| **Pearl White** | `#FAFBFF` | Page background |
| **Soft Lavender** | `#F0F2FF` | Card backgrounds, subtle fills |
| **Cool Mist** | `#E8ECFF` | Tab backgrounds, hover states |
| **Periwinkle** | `#6C7FD8` | Primary buttons, accents |
| **Iris Blue** | `#4F63C8` | Primary hover, CTA |
| **Deep Indigo** | `#2D3A8C` | Headings, dark text |
| **Slate Navy** | `#1E2557` | Footer text, strong contrast |
| **Seafoam** | `#5ECFB1` | Active/success status |
| **Coral Glow** | `#F27A6B` | Deactive/warning status |
| **Warm Sky** | `#7BB8F5` | Enable/info status |
| **Border Grey** | `#DDE1F5` | Card borders, dividers |
| **Text Mid** | `#5A6178` | Body paragraphs |

---

## 📁 Project Structure

```
integration-manager/
├── backend/                    # Django project
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── integrations/           # Django app
│       ├── __init__.py
│       ├── admin.py
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       └── migrations/
│           └── __init__.py
└── frontend/                   # React project
    ├── package.json
    ├── .env
    ├── public/
    │   └── index.html
    └── src/
        ├── index.js
        ├── App.js
        ├── styles/
        │   └── global.css
        ├── api/
        │   └── integrations.js
        ├── components/
        │   ├── Navbar.js
        │   ├── SearchBar.js
        │   ├── IntegrationCard.js
        │   ├── AdminTable.js
        │   └── AdminModal.js
        └── pages/
            ├── UserPage.js
            └── AdminPage.js
```

---

## ⚙️ Prerequisites

- Python 3.10+
- Node.js 18+
- pip
- npm or yarn

---

## 🐍 BACKEND SETUP (Django)

### Step 1 — Create & activate virtual environment

```bash
mkdir integration-manager && cd integration-manager
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### Step 2 — Install dependencies

```bash
pip install django djangorestframework django-cors-headers pillow
```

Create `backend/requirements.txt`:
```
django>=4.2
djangorestframework>=3.14
django-cors-headers>=4.2
pillow>=10.0
```

### Step 3 — Create Django project and app

```bash
django-admin startproject config backend
cd backend
python manage.py startapp integrations
```

### Step 4 — Configure `backend/config/settings.py`

Replace / add these sections:

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'your-secret-key-change-in-production'

DEBUG = True

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'integrations',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',   # ← must be first
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

STATIC_URL = '/static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
}
```

### Step 5 — Create `backend/integrations/models.py`

```python
from django.db import models

class Integration(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('deactive', 'Deactive'),
        ('enable', 'Enable'),
    ]

    logo = models.ImageField(upload_to='integration_logos/', blank=True, null=True)
    heading = models.CharField(max_length=255)
    paragraph = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='enable')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'integrations'
        ordering = ['-created_at']

    def __str__(self):
        return self.heading
```

### Step 6 — Create `backend/integrations/serializers.py`

```python
from rest_framework import serializers
from .models import Integration

class IntegrationSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()

    class Meta:
        model = Integration
        fields = ['id', 'logo', 'logo_url', 'heading', 'paragraph', 'status', 'created_at', 'updated_at']

    def get_logo_url(self, obj):
        request = self.context.get('request')
        if obj.logo and request:
            return request.build_absolute_uri(obj.logo.url)
        return None
```

### Step 7 — Create `backend/integrations/views.py`

```python
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from .models import Integration
from .serializers import IntegrationSerializer


class IntegrationViewSet(viewsets.ModelViewSet):
    queryset = Integration.objects.all()
    serializer_class = IntegrationSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['heading', 'paragraph']
    ordering_fields = ['created_at', 'heading', 'status']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticatedOrReadOnly()]

    def get_queryset(self):
        qs = Integration.objects.all()
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

    @action(detail=True, methods=['patch'], url_path='toggle-status')
    def toggle_status(self, request, pk=None):
        """
        End-user action: toggle between active <-> deactive.
        Admin-only action for enable -> active is handled via standard update.
        """
        integration = self.get_object()

        new_status = request.data.get('status')
        allowed_transitions = {
            'active': 'deactive',
            'deactive': 'active',
            'enable': 'active',   # clicking Enable moves card to subscribed
        }

        if new_status is None:
            # Auto-toggle
            new_status = allowed_transitions.get(integration.status)

        if new_status not in dict(Integration.STATUS_CHOICES):
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

        integration.status = new_status
        integration.save()
        serializer = self.get_serializer(integration, context={'request': request})
        return Response(serializer.data)
```

### Step 8 — Create `backend/integrations/urls.py`

```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import IntegrationViewSet

router = DefaultRouter()
router.register(r'integrations', IntegrationViewSet, basename='integration')

urlpatterns = [
    path('', include(router.urls)),
]
```

### Step 9 — Update `backend/config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('integrations.urls')),
    path('api-auth/', include('rest_framework.urls')),  # Login for DRF browsable API
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

### Step 10 — Create `backend/integrations/admin.py`

```python
from django.contrib import admin
from .models import Integration

@admin.register(Integration)
class IntegrationAdmin(admin.ModelAdmin):
    list_display = ['id', 'heading', 'status', 'created_at', 'updated_at']
    list_filter = ['status']
    search_fields = ['heading', 'paragraph']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at']
```

### Step 11 — Run migrations & create superuser

```bash
cd backend
python manage.py makemigrations integrations
python manage.py migrate
python manage.py createsuperuser
# Follow prompts: username, email, password
```

### Step 12 — Start Django server

```bash
python manage.py runserver
# Runs at http://127.0.0.1:8000
# Admin panel: http://127.0.0.1:8000/admin/
# API: http://127.0.0.1:8000/api/v1/integrations/
```

---

## ⚛️ FRONTEND SETUP (React)

### Step 1 — Create React app

```bash
# From project root (integration-manager/)
npx create-react-app frontend
cd frontend
```

### Step 2 — Install dependencies

```bash
npm install axios react-router-dom
```

### Step 3 — Create `.env` in `frontend/`

```
REACT_APP_API_BASE=http://127.0.0.1:8000/api/v1
REACT_APP_ADMIN_API_BASE=http://127.0.0.1:8000
```

### Step 4 — Replace `src/index.js`

```js
import React from 'react';
import ReactDOM from 'react-dom/client';
import './styles/global.css';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<React.StrictMode><App /></React.StrictMode>);
```

### Step 5 — Create `src/styles/global.css`

```css
/* =============================================
   INTEGRATION MANAGER — GLOBAL STYLES
   Color Palette:
   Pearl White:   #FAFBFF  (bg)
   Soft Lavender: #F0F2FF  (card bg)
   Cool Mist:     #E8ECFF  (tabs bg)
   Periwinkle:    #6C7FD8  (primary)
   Iris Blue:     #4F63C8  (primary hover)
   Deep Indigo:   #2D3A8C  (headings)
   Slate Navy:    #1E2557  (strong text)
   Seafoam:       #5ECFB1  (active/success)
   Coral Glow:    #F27A6B  (deactive/warning)
   Warm Sky:      #7BB8F5  (enable/info)
   Border Grey:   #DDE1F5  (borders)
   Text Mid:      #5A6178  (body text)
============================================= */

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --color-bg:        #FAFBFF;
  --color-card:      #F0F2FF;
  --color-tab-bg:    #E8ECFF;
  --color-primary:   #6C7FD8;
  --color-primary-h: #4F63C8;
  --color-heading:   #2D3A8C;
  --color-strong:    #1E2557;
  --color-active:    #5ECFB1;
  --color-deactive:  #F27A6B;
  --color-enable:    #7BB8F5;
  --color-border:    #DDE1F5;
  --color-text:      #5A6178;
  --radius-card:     16px;
  --shadow-card:     0 2px 16px rgba(108,127,216,0.10);
  --shadow-hover:    0 8px 32px rgba(108,127,216,0.18);
  --font-head:       'DM Sans', 'Segoe UI', sans-serif;
  --font-body:       'DM Sans', 'Segoe UI', sans-serif;
  --transition:      all 0.22s cubic-bezier(.4,0,.2,1);
}

body {
  font-family: var(--font-body);
  background: linear-gradient(135deg, #FAFBFF 0%, #EEF1FF 50%, #F5F0FF 100%);
  min-height: 100vh;
  color: var(--color-text);
}

/* NAVBAR */
.navbar {
  background: rgba(255,255,255,0.85);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--color-border);
  padding: 0 2rem;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 2px 12px rgba(108,127,216,0.07);
}
.navbar-brand {
  font-size: 1.3rem;
  font-weight: 700;
  color: var(--color-heading);
  letter-spacing: -0.5px;
}
.navbar-brand span { color: var(--color-primary); }
.navbar-links { display: flex; gap: 1rem; align-items: center; }
.nav-link {
  text-decoration: none;
  color: var(--color-text);
  font-weight: 500;
  padding: 0.4rem 1rem;
  border-radius: 8px;
  transition: var(--transition);
}
.nav-link:hover, .nav-link.active {
  background: var(--color-tab-bg);
  color: var(--color-primary);
}

/* TABS */
.tabs-container {
  display: flex;
  gap: 0.5rem;
  background: var(--color-tab-bg);
  padding: 6px;
  border-radius: 12px;
  margin-bottom: 1.5rem;
  width: fit-content;
}
.tab-btn {
  padding: 0.55rem 1.4rem;
  border: none;
  border-radius: 9px;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  background: transparent;
  color: var(--color-text);
  transition: var(--transition);
}
.tab-btn.active {
  background: white;
  color: var(--color-primary);
  box-shadow: 0 2px 8px rgba(108,127,216,0.13);
}

/* SEARCH */
.search-wrapper {
  position: relative;
  max-width: 360px;
}
.search-input {
  width: 100%;
  padding: 0.6rem 1rem 0.6rem 2.6rem;
  border: 1.5px solid var(--color-border);
  border-radius: 10px;
  background: white;
  font-size: 0.92rem;
  color: var(--color-strong);
  outline: none;
  transition: var(--transition);
}
.search-input:focus { border-color: var(--color-primary); box-shadow: 0 0 0 3px rgba(108,127,216,0.12); }
.search-icon {
  position: absolute;
  left: 0.8rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--color-primary);
  font-size: 1rem;
  pointer-events: none;
}

/* PAGE LAYOUT */
.page-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 1.5rem;
}
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 2rem;
  flex-wrap: wrap;
  gap: 1rem;
}
.page-title {
  font-size: 1.7rem;
  font-weight: 700;
  color: var(--color-heading);
  letter-spacing: -0.5px;
}

/* CARDS GRID */
.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
}

/* INTEGRATION CARD */
.int-card {
  background: white;
  border: 1.5px solid var(--color-border);
  border-radius: var(--radius-card);
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  box-shadow: var(--shadow-card);
  transition: var(--transition);
}
.int-card:hover {
  box-shadow: var(--shadow-hover);
  transform: translateY(-3px);
  border-color: var(--color-primary);
}
.card-logo {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  object-fit: cover;
  background: var(--color-tab-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
}
.card-logo img { width: 56px; height: 56px; border-radius: 12px; object-fit: cover; }
.card-heading {
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--color-heading);
}
.card-paragraph {
  font-size: 0.88rem;
  color: var(--color-text);
  line-height: 1.55;
  flex: 1;
}
.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 0.75rem;
  border-top: 1px solid var(--color-border);
  margin-top: auto;
}
.status-badge {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 0.25rem 0.7rem;
  border-radius: 20px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.status-badge.active  { background: rgba(94,207,177,0.15); color: #27917A; }
.status-badge.deactive { background: rgba(242,122,107,0.15); color: #C0433A; }
.status-badge.enable  { background: rgba(123,184,245,0.15); color: #2B7FC5; }

/* CARD BUTTONS */
.btn {
  border: none;
  border-radius: 8px;
  padding: 0.45rem 1.1rem;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: var(--transition);
}
.btn-primary   { background: var(--color-primary); color: white; }
.btn-primary:hover { background: var(--color-primary-h); transform: scale(1.04); }
.btn-success   { background: rgba(94,207,177,0.15); color: #27917A; border: 1.5px solid rgba(94,207,177,0.4); }
.btn-success:hover { background: rgba(94,207,177,0.28); }
.btn-danger    { background: rgba(242,122,107,0.12); color: #C0433A; border: 1.5px solid rgba(242,122,107,0.35); }
.btn-danger:hover { background: rgba(242,122,107,0.25); }
.btn-info      { background: rgba(123,184,245,0.15); color: #2B7FC5; border: 1.5px solid rgba(123,184,245,0.4); }
.btn-info:hover { background: rgba(123,184,245,0.28); }

/* EMPTY STATE */
.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 4rem 2rem;
  color: var(--color-text);
}
.empty-state h3 { color: var(--color-heading); margin-bottom: 0.5rem; }

/* ADMIN TABLE */
.admin-table-wrapper {
  background: white;
  border-radius: 16px;
  border: 1.5px solid var(--color-border);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}
.admin-controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.25rem 1.5rem;
  border-bottom: 1px solid var(--color-border);
  flex-wrap: wrap;
  gap: 1rem;
}
.admin-controls-right { display: flex; gap: 0.75rem; align-items: center; }

select.filter-select {
  padding: 0.55rem 1rem;
  border: 1.5px solid var(--color-border);
  border-radius: 10px;
  background: white;
  font-size: 0.9rem;
  color: var(--color-strong);
  outline: none;
  cursor: pointer;
}
select.filter-select:focus { border-color: var(--color-primary); }

table.int-table { width: 100%; border-collapse: collapse; }
table.int-table thead tr {
  background: var(--color-tab-bg);
}
table.int-table th {
  padding: 0.9rem 1.2rem;
  text-align: left;
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--color-heading);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
table.int-table td {
  padding: 0.9rem 1.2rem;
  font-size: 0.9rem;
  border-top: 1px solid var(--color-border);
  color: var(--color-text);
  vertical-align: middle;
}
table.int-table tbody tr:hover { background: var(--color-card); }
.table-logo { width: 36px; height: 36px; border-radius: 8px; object-fit: cover; }

.action-btns { display: flex; gap: 0.5rem; }
.btn-sm { padding: 0.3rem 0.75rem; font-size: 0.8rem; border-radius: 7px; }

/* MODAL */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(30,37,87,0.35);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
}
.modal-box {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  width: 100%;
  max-width: 500px;
  box-shadow: 0 24px 60px rgba(30,37,87,0.2);
}
.modal-title {
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--color-heading);
  margin-bottom: 1.5rem;
}
.form-group { margin-bottom: 1.1rem; }
.form-label {
  display: block;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--color-heading);
  margin-bottom: 0.4rem;
}
.form-input, .form-textarea, .form-select {
  width: 100%;
  padding: 0.65rem 1rem;
  border: 1.5px solid var(--color-border);
  border-radius: 10px;
  font-size: 0.92rem;
  color: var(--color-strong);
  outline: none;
  transition: var(--transition);
  font-family: var(--font-body);
}
.form-input:focus, .form-textarea:focus, .form-select:focus {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(108,127,216,0.12);
}
.form-textarea { min-height: 90px; resize: vertical; }
.modal-actions { display: flex; justify-content: flex-end; gap: 0.75rem; margin-top: 1.5rem; }

/* LOADING */
.loading-state { text-align: center; padding: 3rem; color: var(--color-primary); font-weight: 600; }
```

### Step 6 — Create `src/api/integrations.js`

```js
import axios from 'axios';

const API = axios.create({
  baseURL: process.env.REACT_APP_API_BASE,
  withCredentials: true,
});

export const getIntegrations = (params = {}) => API.get('/integrations/', { params });
export const createIntegration = (data) => API.post('/integrations/', data, {
  headers: { 'Content-Type': 'multipart/form-data' }
});
export const updateIntegration = (id, data) => API.patch(`/integrations/${id}/`, data, {
  headers: { 'Content-Type': 'multipart/form-data' }
});
export const deleteIntegration = (id) => API.delete(`/integrations/${id}/`);
export const toggleStatus = (id, status) => API.patch(`/integrations/${id}/toggle-status/`, { status });
```

### Step 7 — Create `src/components/SearchBar.js`

```jsx
import React from 'react';

export default function SearchBar({ value, onChange, placeholder = 'Search...' }) {
  return (
    <div className="search-wrapper">
      <span className="search-icon">🔍</span>
      <input
        className="search-input"
        type="text"
        placeholder={placeholder}
        value={value}
        onChange={e => onChange(e.target.value)}
      />
    </div>
  );
}
```

### Step 8 — Create `src/components/IntegrationCard.js`

```jsx
import React from 'react';

export default function IntegrationCard({ item, onToggle, tab }) {
  const logoEl = item.logo_url
    ? <img src={item.logo_url} alt={item.heading} />
    : <span>🔌</span>;

  const renderFooter = () => {
    if (tab === 'subscribed') {
      return (
        <div className="card-footer">
          <span className={`status-badge ${item.status}`}>{item.status}</span>
          {item.status === 'active' && (
            <button className="btn btn-danger btn-sm" onClick={() => onToggle(item.id, 'deactive')}>
              Unsubscribe
            </button>
          )}
          {item.status === 'deactive' && (
            <button className="btn btn-success btn-sm" onClick={() => onToggle(item.id, 'active')}>
              Subscribe
            </button>
          )}
        </div>
      );
    }
    // New integration tab — only 'enable' status cards shown here
    return (
      <div className="card-footer">
        <span className="status-badge enable">Available</span>
        <button className="btn btn-info btn-sm" onClick={() => onToggle(item.id, 'active')}>
          Enable
        </button>
      </div>
    );
  };

  return (
    <div className="int-card">
      <div className="card-logo">{logoEl}</div>
      <div className="card-heading">{item.heading}</div>
      <div className="card-paragraph">{item.paragraph}</div>
      {renderFooter()}
    </div>
  );
}
```

### Step 9 — Create `src/pages/UserPage.js`

```jsx
import React, { useState, useEffect, useCallback } from 'react';
import { getIntegrations, toggleStatus } from '../api/integrations';
import IntegrationCard from '../components/IntegrationCard';
import SearchBar from '../components/SearchBar';

export default function UserPage() {
  const [tab, setTab] = useState('subscribed');
  const [items, setItems] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const statusParam = tab === 'subscribed' ? undefined : 'enable';
      const res = await getIntegrations({ status: statusParam, search });
      // For subscribed tab, show active + deactive (not enable)
      let data = res.data.results || res.data;
      if (tab === 'subscribed') {
        data = data.filter(d => d.status === 'active' || d.status === 'deactive');
      }
      setItems(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }, [tab, search]);

  useEffect(() => { fetchData(); }, [fetchData]);

  const handleToggle = async (id, newStatus) => {
    await toggleStatus(id, newStatus);
    fetchData();
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <h1 className="page-title">Integrations</h1>
        </div>
        <SearchBar value={search} onChange={setSearch} placeholder="Search integrations..." />
      </div>

      <div className="tabs-container">
        <button className={`tab-btn ${tab === 'subscribed' ? 'active' : ''}`} onClick={() => setTab('subscribed')}>
          Subscribed Integrations
        </button>
        <button className={`tab-btn ${tab === 'new' ? 'active' : ''}`} onClick={() => setTab('new')}>
          New Integration
        </button>
      </div>

      {loading ? (
        <div className="loading-state">Loading...</div>
      ) : (
        <div className="cards-grid">
          {items.length === 0 ? (
            <div className="empty-state">
              <h3>No integrations found</h3>
              <p>{tab === 'subscribed' ? 'You haven't subscribed to any integrations yet.' : 'No new integrations available.'}</p>
            </div>
          ) : (
            items.map(item => (
              <IntegrationCard key={item.id} item={item} onToggle={handleToggle} tab={tab} />
            ))
          )}
        </div>
      )}
    </div>
  );
}
```

### Step 10 — Create `src/components/AdminModal.js`

```jsx
import React, { useState, useEffect } from 'react';

export default function AdminModal({ item, onClose, onSave }) {
  const [form, setForm] = useState({
    heading: '', paragraph: '', status: 'enable', logo: null
  });

  useEffect(() => {
    if (item) setForm({ heading: item.heading, paragraph: item.paragraph, status: item.status, logo: null });
  }, [item]);

  const handleChange = e => {
    const { name, value, files } = e.target;
    setForm(f => ({ ...f, [name]: files ? files[0] : value }));
  };

  const handleSubmit = () => {
    const fd = new FormData();
    fd.append('heading', form.heading);
    fd.append('paragraph', form.paragraph);
    fd.append('status', form.status);
    if (form.logo) fd.append('logo', form.logo);
    onSave(fd);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-box" onClick={e => e.stopPropagation()}>
        <div className="modal-title">{item ? 'Edit Integration' : 'Add Integration'}</div>

        <div className="form-group">
          <label className="form-label">Heading</label>
          <input className="form-input" name="heading" value={form.heading} onChange={handleChange} placeholder="Integration name" />
        </div>

        <div className="form-group">
          <label className="form-label">Paragraph</label>
          <textarea className="form-textarea" name="paragraph" value={form.paragraph} onChange={handleChange} placeholder="Description..." />
        </div>

        <div className="form-group">
          <label className="form-label">Status</label>
          <select className="form-select" name="status" value={form.status} onChange={handleChange}>
            <option value="enable">Enable</option>
            <option value="active">Active</option>
            <option value="deactive">Deactive</option>
          </select>
        </div>

        <div className="form-group">
          <label className="form-label">Logo (Image)</label>
          <input type="file" accept="image/*" name="logo" onChange={handleChange} />
        </div>

        <div className="modal-actions">
          <button className="btn btn-danger" onClick={onClose}>Cancel</button>
          <button className="btn btn-primary" onClick={handleSubmit}>Save</button>
        </div>
      </div>
    </div>
  );
}
```

### Step 11 — Create `src/components/AdminTable.js`

```jsx
import React, { useState, useEffect, useCallback } from 'react';
import { getIntegrations, createIntegration, updateIntegration, deleteIntegration } from '../api/integrations';
import SearchBar from '../components/SearchBar';
import AdminModal from '../components/AdminModal';

export default function AdminTable() {
  const [items, setItems] = useState([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [modal, setModal] = useState(null); // null | 'add' | item
  const [loading, setLoading] = useState(true);

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const res = await getIntegrations({ search, status: statusFilter });
      setItems(res.data.results || res.data);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, [search, statusFilter]);

  useEffect(() => { fetchData(); }, [fetchData]);

  const handleSave = async (fd) => {
    try {
      if (modal && modal !== 'add') await updateIntegration(modal.id, fd);
      else await createIntegration(fd);
      setModal(null);
      fetchData();
    } catch (e) { alert('Error saving. Make sure you are logged in as admin.'); }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this integration?')) return;
    await deleteIntegration(id);
    fetchData();
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">Admin — Integrations</h1>
        <button className="btn btn-primary" onClick={() => setModal('add')}>+ Add Integration</button>
      </div>

      <div className="admin-table-wrapper">
        <div className="admin-controls">
          <SearchBar value={search} onChange={setSearch} placeholder="Search..." />
          <div className="admin-controls-right">
            <select className="filter-select" value={statusFilter} onChange={e => setStatusFilter(e.target.value)}>
              <option value="">All Statuses</option>
              <option value="active">Active</option>
              <option value="deactive">Deactive</option>
              <option value="enable">Enable</option>
            </select>
          </div>
        </div>

        {loading ? <div className="loading-state">Loading...</div> : (
          <table className="int-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Logo</th>
                <th>Heading</th>
                <th>Paragraph</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map(item => (
                <tr key={item.id}>
                  <td>{item.id}</td>
                  <td>
                    {item.logo_url
                      ? <img src={item.logo_url} alt="" className="table-logo" />
                      : <span>🔌</span>
                    }
                  </td>
                  <td><strong>{item.heading}</strong></td>
                  <td style={{maxWidth:'220px', overflow:'hidden', textOverflow:'ellipsis', whiteSpace:'nowrap'}}>{item.paragraph}</td>
                  <td><span className={`status-badge ${item.status}`}>{item.status}</span></td>
                  <td>
                    <div className="action-btns">
                      <button className="btn btn-primary btn-sm" onClick={() => setModal(item)}>Edit</button>
                      <button className="btn btn-danger btn-sm" onClick={() => handleDelete(item.id)}>Delete</button>
                    </div>
                  </td>
                </tr>
              ))}
              {items.length === 0 && (
                <tr><td colSpan="6" style={{textAlign:'center', padding:'2rem'}}>No integrations found.</td></tr>
              )}
            </tbody>
          </table>
        )}
      </div>

      {modal && (
        <AdminModal
          item={modal === 'add' ? null : modal}
          onClose={() => setModal(null)}
          onSave={handleSave}
        />
      )}
    </div>
  );
}
```

### Step 12 — Create `src/components/Navbar.js`

```jsx
import React from 'react';

export default function Navbar({ view, setView }) {
  return (
    <nav className="navbar">
      <div className="navbar-brand">Integration<span>Hub</span></div>
      <div className="navbar-links">
        <button className={`nav-link ${view === 'user' ? 'active' : ''}`} onClick={() => setView('user')}>
          User View
        </button>
        <button className={`nav-link ${view === 'admin' ? 'active' : ''}`} onClick={() => setView('admin')}>
          Admin Panel
        </button>
      </div>
    </nav>
  );
}
```

### Step 13 — Create `src/App.js`

```jsx
import React, { useState } from 'react';
import Navbar from './components/Navbar';
import UserPage from './pages/UserPage';
import AdminTable from './components/AdminTable';

export default function App() {
  const [view, setView] = useState('user');

  return (
    <>
      <Navbar view={view} setView={setView} />
      {view === 'user' ? <UserPage /> : <AdminTable />}
    </>
  );
}
```

### Step 14 — Start React app

```bash
# Inside frontend/
npm start
# Runs at http://localhost:3000
```

---

## 🔐 API Endpoints Reference

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/v1/integrations/` | Public | List all integrations (filterable) |
| GET | `/api/v1/integrations/?status=enable` | Public | New/enable integrations |
| GET | `/api/v1/integrations/?status=active` | Public | Active integrations |
| GET | `/api/v1/integrations/?search=keyword` | Public | Search integrations |
| POST | `/api/v1/integrations/` | Admin only | Create integration |
| PATCH | `/api/v1/integrations/{id}/` | Admin only | Update integration |
| DELETE | `/api/v1/integrations/{id}/` | Admin only | Delete integration |
| PATCH | `/api/v1/integrations/{id}/toggle-status/` | Auth | Toggle status |
| GET/POST | `/admin/` | Admin only | Django admin panel |

---

## 🚀 Running Both Servers (Summary)

**Terminal 1 — Backend:**
```bash
cd integration-manager/backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python manage.py runserver
```

**Terminal 2 — Frontend:**
```bash
cd integration-manager/frontend
npm start
```

**Access:**
- App (User): http://localhost:3000
- Admin Panel (React): Click "Admin Panel" in navbar
- Django Admin: http://127.0.0.1:8000/admin/
- API Browser: http://127.0.0.1:8000/api/v1/

---

## ⚡ Quick Test Flow

1. Open http://127.0.0.1:8000/admin/ → login with superuser
2. Go to Integrations → Add a few entries with status "enable" and "active"
3. Open http://localhost:3000 → User View
4. "New Integration" tab shows "enable" cards → click **Enable** → card moves to Subscribed tab
5. "Subscribed Integrations" shows active/deactive → toggle Subscribe/Unsubscribe
6. Click **Admin Panel** in navbar → full CRUD table with search + filter

---

## 📝 Notes

- **Authentication for admin actions**: The DRF `IsAdminUser` permission requires Django session auth. For production, use JWT (djangorestframework-simplejwt) and update the frontend to send Authorization headers.
- **For production**: Set `DEBUG=False`, configure `ALLOWED_HOSTS`, use PostgreSQL, and serve React build via Nginx or a CDN.
- **CORS**: Already configured for localhost:3000. Update `CORS_ALLOWED_ORIGINS` for production domain.
