# PD4 Render deployment

Deploy this branch as a Python **Web Service** rooted at the repository root. Use the existing Supabase PostgreSQL database and a private Supabase Storage bucket for item photos. Keep auto-deploy off until the first deployment is approved.

## Render commands

Build

```sh
python -m pip install -r requirements.txt && python manage.py check --deploy && python manage.py collectstatic --noinput
```

Start

```sh
gunicorn Kamustuffs.wsgi:application --bind "0.0.0.0:$PORT"
```

The build and start commands do not run migrations. The repository pins Python through `.python-version`.

## Render environment

| Variable | Value |
| --- | --- |
| `KAMUSTUFFS_ENV` | `production`. Render also supplies `RENDER=true`. |
| `SECRET_KEY` | A stable, unique random Django secret. Generate one with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` on a trusted machine. |
| `ALLOWED_HOSTS` | Comma-separated deployed hostnames, such as `your-service.onrender.com`. Omit schemes and paths. |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated HTTPS origins, such as `https://your-service.onrender.com`. Include any deployed custom origin used for form submissions. |
| `DB_HOST`, `DB_USER`, `DB_PASSWORD` | Supabase **Connect → Session pooler** host and username, plus the database password. |
| `DB_NAME`, `DB_PORT` | Copy from the Supabase connection details. Defaults are `postgres` and `5432`. |
| `SUPABASE_S3_ENDPOINT`, `SUPABASE_S3_REGION` | HTTPS S3 endpoint and region shown in Supabase Storage settings. |
| `SUPABASE_S3_BUCKET` | Name of the private bucket, for example `kamustuffs-media`. |
| `SUPABASE_S3_ACCESS_KEY_ID`, `SUPABASE_S3_SECRET_ACCESS_KEY` | Server-side Supabase Storage S3 access keys. Keep them in Render's environment settings. |

Render supplies `PORT`. Production forces `DEBUG=False` and rejects a truthy `USE_SQLITE`. Keep any local `.env` out of Git. Local development can continue to use `.env`, SQLite, and the local `media/` directory.

HTTPS redirects, secure session and CSRF cookies, and one-year HSTS are enabled. HSTS subdomain coverage and preload are deliberately deferred until the domain owner verifies the entire domain is ready. Django's deploy check reports those two opt-in settings as warnings.

## Photos and first deployment

1. Create a private Supabase Storage bucket, enable the S3 protocol, and generate server-side S3 credentials. New item photos will be stored in that bucket and displayed through signed URLs that expire after one hour.
2. Copy any existing photo files from the original `media/` directory into the bucket with their **exact relative keys**. For example, copy `media/items/drill.png` to `items/drill.png`. Database records already store the relative key, so copying the files preserves the existing references. Restore any missing source files from a backup.
3. After approval, confirm the target Supabase project and take a backup. From a trusted shell using the same production environment, run `python manage.py migrate --plan`. Review every pending migration before running `python manage.py migrate --noinput`.
4. On a paid Render web service, the approved migration command can run as the pre-deploy command. On a free service, run it from the trusted shell before deploying. Run migrations once per release, outside Gunicorn startup.
5. Deploy and smoke-test HTTPS, login, the dashboard, the custom 404 page, and an existing photo. Verify a test upload in staging or with an approved test item.

References

- [Render Django deployment](https://render.com/docs/deploy-django)
- [Render deploy commands](https://render.com/docs/deploys)
- [Supabase PostgreSQL connection options](https://supabase.com/docs/guides/database/connecting-to-postgres)
- [Supabase Storage S3 credentials](https://supabase.com/docs/guides/storage/s3/authentication)
