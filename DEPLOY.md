# Deploy Smart Parking Manager on Render

## 1. Push this folder to GitHub

From `smart_parking_manager/`:

```bash
git init
git add .
git commit -m "Smart Parking Manager Django app"
gh repo create smart-parking-manager --public --source=. --remote=origin --push
```

Or create an empty repo on GitHub, then:

```bash
git remote add origin https://github.com/<YOUR_USERNAME>/smart-parking-manager.git
git branch -M main
git push -u origin main
```

## 2. Create a Render Web Service

1. Go to [https://dashboard.render.com](https://dashboard.render.com) → **New** → **Web Service**
2. Connect the GitHub repo `smart-parking-manager`
3. Use the settings below

### Render form values

| Field | Value |
|--------|--------|
| **Name** | `smart-parking-manager` (any name) |
| **Region** | closest to you (e.g. Singapore) |
| **Root Directory** | leave **empty** (repo root is this app) |
| **Runtime** | `Python 3` |
| **Build Command** | `chmod +x build.sh && ./build.sh` |
| **Start Command** | `gunicorn smart_parking.wsgi:application --bind 0.0.0.0:$PORT` |
| **Instance type** | Free |

### Environment Variables (Environment tab)

| Key | Value |
|-----|--------|
| `SECRET_KEY` | click **Generate** or paste a long random string |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `.onrender.com` *(after first deploy, replace with your real host e.g. `smart-parking-manager.onrender.com`)* |
| `CSRF_TRUSTED_ORIGINS` | `https://YOUR-SERVICE-NAME.onrender.com` *(use your exact Render URL with `https://`)* |
| `PYTHON_VERSION` | `3.12.8` |

Example after Render gives you a URL like `https://smart-parking-manager.onrender.com`:

```
SECRET_KEY=<long-random-string>
DEBUG=False
ALLOWED_HOSTS=smart-parking-manager.onrender.com
CSRF_TRUSTED_ORIGINS=https://smart-parking-manager.onrender.com
PYTHON_VERSION=3.12.8
```

## 3. Demo logins (seeded on every build)

| Role | Username | Password |
|------|----------|----------|
| Attendant | `attendant` | `attend123` |
| Manager | `manager` | `manage123` |

After login you are redirected to the **Parking Map**.

## Note about SQLite on Render

Free Render disks are ephemeral: parking data can reset when the service redeploys or sleeps. Demo users are recreated by `setup_parking` on each build. For permanent data later, attach a Render Disk or switch to Postgres.
