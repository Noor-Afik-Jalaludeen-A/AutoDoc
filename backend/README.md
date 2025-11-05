# AutoDoc Backend (Django REST)

## Setup

1. Create venv and install deps
```bash
python -m venv venv
venv\Scripts\pip install -r requirements.txt
```

2. Configure environment
- Copy `.env.sample` to `.env` and fill values.

3. Run migrations and start server
```bash
venv\Scripts\python manage.py migrate
venv\Scripts\python manage.py runserver 0.0.0.0:8000
```

## Endpoints
- `POST /api/generate/` body `{ "repo_url": "https://github.com/user/repo.git" }`
- `GET/POST /api/repositories/`
- `GET /api/repositories/{id}/`
- Auth via `dj-rest-auth` (`/auth/` and `/auth/registration/`)

## Notes
- PostgreSQL settings via env.
- Git repos are cloned under `~/.autodoc/repos/{user_id}/{repo_name}`.
- OpenAI key optional; falls back to basic README if missing.



