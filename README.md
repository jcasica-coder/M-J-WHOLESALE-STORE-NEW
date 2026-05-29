# M-J Wholesale Store

Django wholesale store app prepared for deployment.

## Local setup

```bash
python -m venv .venv
.venv/Scripts/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py populate_sample_data
python manage.py runserver
```

## Render deployment

1. Push this folder to GitHub.
2. In Render, create a Blueprint from the repository. Render can use `render.yaml` to create the web service and PostgreSQL database.
3. If you create the Web Service manually instead, use these commands:
   - Build command: `bash build.sh`
   - Start command: `gunicorn system_project.wsgi:application`
4. Set or confirm these environment variables:
   - `DJANGO_SECRET_KEY`: long random secret value.
   - `DJANGO_DEBUG`: `False`.
   - `DJANGO_TIME_ZONE`: `Asia/Manila`.
   - `DATABASE_URL`: Render PostgreSQL internal database URL, if using PostgreSQL.
   - `OWNER_GCASH_NUMBER`: store payment number.
5. After the first deploy, run `python manage.py populate_sample_data` from the Render shell if you want starter products.

The app automatically trusts Render's generated hostname through `RENDER_EXTERNAL_HOSTNAME`. For a custom domain, add:
   - `DJANGO_ALLOWED_HOSTS`: your custom domain.
   - `DJANGO_CSRF_TRUSTED_ORIGINS`: `https://your-domain.example.com`.

Uploaded media files need persistent storage or external object storage in production. Product seed data uses remote image URLs, so the app can run without committing local media uploads.

## Vercel deployment

The settings auto-detect Vercel and allow `*.vercel.app` preview and production URLs.

Set these Vercel environment variables:
   - `DJANGO_SECRET_KEY`: long random secret value.
   - `DJANGO_DEBUG`: `False`.
   - `DJANGO_TIME_ZONE`: `Asia/Manila`.
   - `DJANGO_ALLOWED_HOSTS`: `m-j-wholesale-store-new.vercel.app`.
   - `DJANGO_CSRF_TRUSTED_ORIGINS`: `https://m-j-wholesale-store-new.vercel.app`.

Vercel serverless storage is temporary. For real orders and product uploads, use a persistent external database through `DATABASE_URL` and object storage for media.

This repository includes a seeded `db.sqlite3` so the Vercel demo loads immediately. At runtime, the app copies that database to the function temp directory so cart, login, and order writes do not fail on Vercel's read-only bundle.
