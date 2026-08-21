# about-us-ewwww-toolkit-repo

# Ignition Auth Kit

A complete, tested FastAPI + JWT + SQLite authentication backend. Registration, login, access/refresh tokens, role-based access control, and real session revocation — all working out of the box.

Stop rebuilding auth from scratch for every new project. Drop this in, change the branding, ship the features that actually matter.

## What you get

- **Register & login** — bcrypt password hashing, email validation, clean error handling
- **Access + refresh tokens** — short-lived JWT access tokens (30 min default), long-lived refresh tokens (7 days default)
- **Role-based access control** — `admin` / `user` roles, protect any route with one dependency
- **Real session revocation** — refresh tokens are tracked in the database and revoked on logout, not just discarded client-side
- **SQLite by default, Postgres-ready** — change one line in `.env` to move to Postgres for production
- **Full OpenAPI docs** — interactive Swagger UI at `/docs`, zero extra setup
- **Brute-force protection** — login attempts are rate-limited (5 per minute per IP) automatically
- **CORS enabled** — ready to be called from a separate frontend out of the box
- **Live testing console** — `live-console.html` lets you click through the entire auth flow against your real running server, no Postman needed

This has been tested end-to-end: register → login → access a protected route → refresh → logout → confirm the old refresh token is rejected. It works.

## Quick start

```bash
# 1. Create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up your environment
cp .env.example .env
# Open .env and set SECRET_KEY to a long random string

# 4. Run it
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` — you'll see interactive API docs where you can try every endpoint directly in the browser.

## API endpoints

| Method | Path | Description | Auth required |
|---|---|---|---|
| POST | `/auth/register` | Create a new user | No |
| POST | `/auth/login` | Get an access + refresh token pair | No |
| POST | `/auth/refresh` | Exchange a refresh token for a new access token | No (valid refresh token) |
| POST | `/auth/logout` | Revoke a refresh token | No (valid refresh token) |
| GET | `/auth/me` | Get the current authenticated user | Yes |
| GET | `/users/protected-example` | Example of a route requiring login | Yes |
| GET | `/users/admin-only` | Example of a route requiring `admin` role | Yes (admin) |

## Project structure

```
app/
├── main.py              # FastAPI app entrypoint
├── database.py          # SQLAlchemy engine + session
├── core/
│   ├── config.py        # Settings (reads from .env)
│   ├── security.py      # Password hashing + JWT creation/verification
│   └── deps.py           # get_current_user, require_admin dependencies
├── models/
│   ├── user.py           # User table (email, hashed password, role)
│   └── session.py         # Refresh token tracking (for revocation)
├── schemas/
│   ├── user.py            # Request/response models for users
│   └── token.py           # Request/response models for tokens
└── routers/
    ├── auth.py            # register, login, refresh, logout, /me
    └── users.py           # protected + admin-only example routes
```

## Extending it

**Add a new protected route:**
```python
from app.core.deps import get_current_user

@router.get("/my-route")
def my_route(current_user: User = Depends(get_current_user)):
    return {"hello": current_user.email}
```

**Add a new admin-only route:**
```python
from app.core.deps import require_admin

@router.get("/admin-route")
def admin_route(admin: User = Depends(require_admin)):
    return {"message": "admins only"}
```

**Move to Postgres for production:**
```env
DATABASE_URL=postgresql://user:password@host:5432/dbname
```
Install `psycopg2-binary` and you're done — no code changes needed.

## Deploying

Works as-is on Render, Railway, Fly.io, or any host that runs a Python ASGI app. Start command:
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```
Remember to set `SECRET_KEY` and `DATABASE_URL` as environment variables in your host's dashboard, not in a committed `.env` file.

## License

You may use this in unlimited personal or client projects, modify it freely, and ship it in commercial products. You may not resell or redistribute this kit itself as a standalone product or template.

---

Built as a starter kit, not a toy example — every endpoint above was tested end-to-end before shipping.
