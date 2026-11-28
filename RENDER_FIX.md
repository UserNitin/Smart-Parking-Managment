# Render: “No link / URL showing”

Your code is already on GitHub:  
https://github.com/UserNitin/Smart-Parking-Managment

Render only shows a public URL **after a Web Service is created**. If you only connected GitHub or used the wrong product type, there will be no link.

## Correct steps (do these exactly)

1. Open https://dashboard.render.com  
2. Click **New +** → **Web Service** (not Static Site, not Cron)  
3. Connect GitHub and select repo: **Smart-Parking-Managment**  
4. Fill:

| Field | Value |
|--------|--------|
| Name | `smart-parking-manager` |
| Language / Runtime | **Python 3** |
| Branch | `main` |
| Root Directory | *(leave blank)* |
| Build Command | `chmod +x build.sh && ./build.sh` |
| Start Command | `gunicorn smart_parking.wsgi:application --bind 0.0.0.0:$PORT` |
| Instance | **Free** |

5. Add Environment Variables:

| Key | Value |
|-----|--------|
| `SECRET_KEY` | click **Generate** |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://smart-parking-manager.onrender.com` |
| `PYTHON_VERSION` | `3.12.8` |

6. Click **Create Web Service** and wait for the build (often 5–10 minutes on free tier).

## Where the link appears

- At the **top** of the service page: something like  
  `https://smart-parking-manager.onrender.com`  
- Or: Dashboard → your service → **Connect** / URL under the service name.

If the name `smart-parking-manager` is taken, Render will use another name — copy **that** URL into `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, then **Manual Deploy → Clear build cache & deploy**.

## If deploy fails (red / Failed)

Open **Logs** and check for errors. Common fixes:

- Build command wrong → use exactly: `chmod +x build.sh && ./build.sh`
- Start command wrong → use exactly: `gunicorn smart_parking.wsgi:application --bind 0.0.0.0:$PORT`
- Missing env vars → add `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`

## Auto-deploy from GitHub

On the Render service page → **Settings** → **Build & Deploy**:

- **Auto-Deploy** = **Yes**
- Branch = `main`

Then every push to GitHub updates Render automatically. Wait a few minutes and check **Events / Logs**.

## After it works

Open the Render URL → **Create an account** or login.  
You should land on the Parking Map.
