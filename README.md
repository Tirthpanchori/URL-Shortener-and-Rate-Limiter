# URL Shortener & Rate Limiter

A production-ready URL shortener backend featuring custom slugs, click analytics, and a sliding-window IP rate limiter. Built with Django REST Framework, PostgreSQL, and Redis.

## Features

- **Base62 Shortening**: Efficiently converts database internal auto-incrementing IDs into tiny, shareable Base62 strings.
- **Custom Slugs**: Users can opt to provide a highly personalized slug for their URLs.
- **Sliding-Window Rate Limiter**: A custom Redis-backed middleware that prevents API abuse (defaults to 10 creations / 60 seconds and 60 redirects / 60 seconds per IP address). This operates on a true sliding window mechanism using Redis Sorted Sets (`ZSET`).
- **Click Analytics**: Automatically captures IP addresses, User-Agents, and precise timestamps on every single redirect hit.
- **Expiration Controls**: URLs can be assigned expiration dates, properly returning an HTTP `410 Gone` response when expired.

## Tech Stack

- **Python & Django REST Framework** 
- **Redis** (Used for sliding-window rate limiting)
- **PostgreSQL** (Support automatically enabled via `psycopg2-binary`)
- **JWT Authentication** (Provided via `rest_framework_simplejwt`)

## Local Setup

### 1. Requirements
Ensure you have Python 3 and **Redis** running locally (Use Memurai if running natively on Windows).

### 2. Environment Variables
Copy the example environment configurations and adjust them:
```bash
cp .env.example .env
```
Ensure `REDIS_HOST` points to your active Redis instance (defaults to `127.0.0.1`).

### 3. Installation
```powershell
# Create & Activate Virtual Environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install Dependencies
pip install -r requirements.txt

# Setup Database
python manage.py makemigrations
python manage.py migrate
```

### 4. Running the Server
```powershell
python manage.py runserver
```

## Core API Endpoints

- `POST /api/auth/register/` - Create a new user account
- `POST /api/auth/login/` - Retrieve JWT Bearer tokens
- `POST /api/urls/` - Shorten a new URL (Optional: include `custom_slug`)
- `GET /api/analytics/<short_code>/` - Retrieve click statistics for a URL you own
- `GET /<short_code>/` - Core redirect engine (Rate Limited)
