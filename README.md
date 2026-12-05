# FastAPI Social Backend

[![tests](https://github.com/Anishbh06/fastapi-social-backend/actions/workflows/ci.yml/badge.svg)](https://github.com/Anishbh06/fastapi-social-backend/actions/workflows/ci.yml)

A small social-media style REST API: users register, log in with JWT, and write posts. Users can only edit or delete their own posts. It is live, so you can try it without installing anything: [open the app](https://live-demos-1usa.onrender.com/social-app/) or the [Swagger UI](https://live-demos-1usa.onrender.com/social/docs). The free host sleeps when idle, so the first request can take up to a minute. To run it yourself, see below.

![Social API live demo](https://raw.githubusercontent.com/Anishbh06/live-demos/main/screenshots/social.png)

- Short demo video: https://www.loom.com/share/88107d4d032047a78b65e2ef4b7ddc4a
- Postman collection: https://www.postman.com/technical-participant-84645882/social-media-backend-fastapi/collection/40622863-8a748c04-e1bf-4410-a82e-10ad5700c67d/

## Stack

FastAPI, SQLAlchemy 2, PostgreSQL, Alembic migrations, JWT (python-jose), Argon2 password hashing, Docker.

## Endpoints

| Method | Path | What it does | Auth |
| --- | --- | --- | --- |
| POST | `/users/` | register | no |
| POST | `/auth/login` | get a bearer token | no |
| GET | `/auth/me` | current user | yes |
| GET | `/posts/?skip=&limit=` | list posts, newest first (limit 1-100) | no |
| POST | `/posts/` | create a post | yes |
| GET | `/posts/me` | my posts | yes |
| PUT | `/posts/{id}` | edit my post (partial update) | yes |
| DELETE | `/posts/{id}` | delete my post | yes |
| GET | `/health` | health check | no |

## Run it

With Docker (starts the API and Postgres, applies migrations):

```bash
cp .env.example .env
docker-compose up --build
```

Docs at http://localhost:8000/docs.

Without Docker, point `DATABASE_URL` in `.env` at any Postgres you have:

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests run against in-memory SQLite, so no database is needed. They cover registration (duplicate email, bad email, short password), login failures, token checks, pagination limits, and the rule that one user cannot edit or delete another user's post.

## Layout

```
app/
  routers/   HTTP layer (users, auth, posts)
  crud/      database queries
  schemas/   request/response models
  models/    SQLAlchemy tables
  core/      settings, JWT and password helpers
alembic/     migrations
tests/
```

## Decisions and known gaps

- Deleting a post that is not yours returns 404 ("not found or not owned"), while editing it returns 403. The two are inconsistent; I would make both 404.
- CORS is open (`*`) because this is a demo. A real deployment should list its frontend origin.
- No refresh tokens or rate limiting yet. Those are the next things I would add.
