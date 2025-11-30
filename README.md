# Django Cookie JWT Auth

A tiny Django project that demonstrates **JWT authentication stored in HttpOnly cookies**,  
with everything prefilled so you can just run it and test it with a simple `test.html` page.

- Python: **3.11**
- Framework: **Django**
- Auth: JWT (access + refresh)
- Storage: SQLite (`app.db`)
- Password hashing: Django built-in hasher (configurable to Argon2)
- Cookies: `access_token`, `refresh_token` (HttpOnly)

The logic is intentionally close to the FastAPI version you built earlier:
same tables, same endpoints, same cookie names.

---

## 1. Project structure

```text
DJANGO_COOKIE_JWT/
├─ manage.py
├─ config/
│  ├─ __init__.py
│  ├─ asgi.py
│  ├─ settings.py
│  ├─ urls.py
│  └─ wsgi.py
├─ accounts/
│  ├─ __init__.py
│  ├─ apps.py
│  ├─ models.py
│  ├─ security.py
│  ├─ views.py
│  └─ migrations/
│     └─ __init__.py
├─ static/
├─ test.html
├─ .gitignore
├─ .env.example
├─ requirements.txt
├─ what_is_jwt.md
└─ README.md
```

Everything is already filled in (`.env`, routes, DB models, HTML tester).

---

## 2. Environment variables

The `.env` file is prepared with `.env.example`.
From the project root (`DJANGO_COOKIE_JWT`), create your local `.env` like this:

```bash
cp .env.example .env
```

`./.env` looks like this:

```env
JWT_KEY=dev_secret_key_change_me_123456!
FRONTEND_ORIGIN=http://127.0.0.1:5500
COOKIE_SECURE=false
DJANGO_SECRET_KEY=django_dev_secret_key_change_me
```

- `JWT_KEY` – secret key used to sign JWT access/refresh tokens (HS256)
- `FRONTEND_ORIGIN` – origin of the static HTML client (we’ll use `http://127.0.0.1:5500`)
- `COOKIE_SECURE` – `false` for local HTTP, set to `true` in production (HTTPS)
- `DJANGO_SECRET_KEY` – Django secret key

You can customize these; the tutorial assumes you keep defaults.

---

## 3. Setup

From the project root (`DJANGO_COOKIE_JWT`):

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Then create the DB tables via Django migrations:

```bash
python manage.py migrate
```

That’s it. No manual editing required.

---

## 4. Run the Django backend

Still in the project root:

```bash
python manage.py runserver 8000
```

If everything is OK you’ll see something like:

```text
Django version X.X, using settings 'config.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

The API is now available at:

- `http://127.0.0.1:8000/` – welcome JSON
- `http://127.0.0.1:8000/auth/signup/`
- `http://127.0.0.1:8000/auth/signin/`
- `http://127.0.0.1:8000/auth/signout/`
- `http://127.0.0.1:8000/auth/me/`
- `http://127.0.0.1:8000/test/`

---

## 5. Run the static HTML test client

We will serve `test.html` using a tiny HTTP server, so the origin becomes  
**`http://127.0.0.1:5500`**, which matches `FRONTEND_ORIGIN` in `.env`.

In another terminal (same folder):

```bash
# make sure you're in DJANGO_COOKIE_JWT
python -m http.server 5500
```

Now open this in your browser:

> `http://127.0.0.1:5500/test.html`

You’ll see a super simple page with buttons for:

- **Sign Up**
- **Sign In**
- **Get Me**
- **Sign Out**

Open the browser console (F12 → Console) to see the responses.

---

## 6. Auth flow — step by step using test.html

### 6.1. Sign Up

1. Open `http://127.0.0.1:5500/test.html`
2. Click **Sign Up**
3. Check the browser dev console:
   - You should see `{ status: "ok", ... }` as JSON

This creates a user with:

- email: `test@example.com`
- username: `jack`
- password: `password123`

If you click it twice, the second time you’ll get “Email already registered.” — that’s expected.

---

### 6.2. Sign In (issue cookies)

1. Click **Sign In**
2. The backend will:
   - Validate email/password
   - Create an access token + refresh token
   - Store them in the `Token` table
   - **Set them as HttpOnly cookies** on the response

You won’t see the cookies in JS (HttpOnly), but you can inspect them:

- Browser DevTools → **Application → Cookies → http://127.0.0.1:8000**

You should see `access_token` and `refresh_token`.

---

### 6.3. Get Me (use cookie authentication)

1. Click **Get Me**
2. The browser automatically sends cookies to `http://127.0.0.1:8000`
3. The backend reads the `access_token` from cookies and decodes it
4. If valid, it returns current user info:

Example JSON:

```json
{
  "uid": 1,
  "email": "test@example.com",
  "username": "jack",
  "is_active": true
}
```

No Authorization header, no manual token handling — only cookies.

---

### 6.4. Sign Out

1. Click **Sign Out**
2. The backend:
   - Deletes the token row from the DB
   - Clears both cookies
3. After that, click **Get Me** again:
   - You should get `401 Unauthorized` — you’re logged out.

---

## 7. API endpoints summary

### `POST /auth/signup/`

Body:

```json
{
  "email": "test@example.com",
  "username": "jack",
  "password": "password123"
}
```

Creates a new user.

---

### `POST /auth/signin/`

Body:

```json
{
  "email": "test@example.com",
  "password": "password123"
}
```

On success:

- Issues new access + refresh JWTs
- Stores them in the `Token` table
- Sends them as `HttpOnly` cookies to the browser.

---

### `GET /auth/me/`

- Uses the cookie `access_token`
- Returns current user info
- Returns `401` if the cookie is missing/invalid/expired.

---

### `POST /auth/signout/`

- Deletes token row from DB
- Clears cookies.

---

## 8. Notes (CSRF & security)

- For simplicity, **CSRF protection is disabled** on `signup`, `signin`, `signout` using `@csrf_exempt`.  
  This is OK for local learning, but **not safe for production**.
- In a real app you would:
  - keep CSRF enabled, or
  - use a proper API-only pattern with CSRF tokens or other defenses.

The main goal here is to mirror your FastAPI cookie-JWT logic in Django,  
so you can compare frameworks with almost identical auth flow.

Enjoy.  
If you break it, that’s also part of learning 🙂
