# Deployment Guide

This guide explains how to deploy API Sentinel to production using Render (backend), Vercel (frontend), and Neon/Supabase (database).

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          Internet                               │
└────────────┬─────────────────────────────────────────────────────┘
             │
    ┌────────┴──────────┐
    │                   │
    ▼                   ▼
  Vercel            Render
  (Frontend)        (Backend API)
  React SPA         FastAPI
                    
                      │
                      ▼
                    Neon/Supabase
                    (PostgreSQL)
```

---

## 1. Database Setup (Neon or Supabase)

### Option A: Neon (Recommended for PostgreSQL focus)

1. Go to [neon.tech](https://neon.tech) and create a free account
2. Create a new project:
   - Project name: `api-sentinel-prod`
   - Region: Select closest to your target users
3. Create a database:
   - Database name: `api_sentinel`
   - Note the connection string (will start with `postgresql://`)
4. Copy the full connection string - you'll need it for backend deployment

**Connection String Format:**
```
postgresql://user:password@host:port/database?sslmode=require
```

### Option B: Supabase

1. Go to [supabase.com](https://supabase.com) and create a free account
2. Create a new project
3. Wait for the database to be provisioned
4. Go to Settings → Database → Connection strings
5. Copy the URI connection string (pgBouncer for better performance)

**Connection String Format:**
```
postgresql://postgres.[project-id]:[password]@[host]:6543/postgres
```

---

## 2. Backend Deployment (Render)

### Step 1: Prepare Backend

Ensure your backend is ready:
- [ ] All Python files compile cleanly
- [ ] `requirements.txt` is up to date
- [ ] `.env.example` is complete with all variables
- [ ] No hardcoded secrets or dev-only code

### Step 2: Create Render Account

1. Go to [render.com](https://render.com)
2. Sign up with GitHub for easiest deployment
3. Create a new account if needed

### Step 3: Deploy Backend

1. Click **New +** → **Web Service**
2. Connect your GitHub repository
3. Fill in deployment details:
   - **Name:** `api-sentinel-backend`
   - **Root Directory:** `backend`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type:** Free or Starter (depends on expected load)

4. Click **Advanced** and add environment variables:

| Variable | Value |
|----------|-------|
| `APP_ENV` | `production` |
| `DATABASE_URL` | *Paste from Neon/Supabase* |
| `JWT_SECRET_KEY` | *Generate strong random string* |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` |
| `MONITOR_WORKER_INTERVAL` | `60` (increase for free tier) |
| `SCHEDULER_ENABLED` | `true` |
| `LOG_LEVEL` | `WARNING` |
| `API_CORS_ORIGINS` | `https://your-frontend-domain.vercel.app` |
| `FRONTEND_URL` | `https://your-frontend-domain.vercel.app` |
| `DATABASE_POOL_SIZE` | `5` |
| `EMAIL_ENABLED` | `false` (or `true` if configured) |
| `SLACK_ENABLED` | `false` (or `true` if configured) |

5. Click **Create Web Service**
6. Wait for deployment to complete
7. Copy the auto-generated URL (e.g., `https://api-sentinel-backend.onrender.com`)

### Step 4: Test Backend Health

```bash
curl https://your-backend-url.onrender.com/health
curl https://your-backend-url.onrender.com/healthz
```

Should return `{"status":"ok","database":"connected","scheduler":"running"}`

---

## 3. Frontend Deployment (Vercel)

### Step 1: Prepare Frontend

1. Update `frontend/.env.example`:
   ```env
   VITE_API_BASE_URL=https://your-backend-url.onrender.com/api
   ```

2. Commit and push to GitHub

### Step 2: Deploy Frontend

1. Go to [vercel.com](https://vercel.com)
2. Sign up or log in with GitHub
3. Click **Add New** → **Project**
4. Import your GitHub repository
5. Select the `frontend` directory as root
6. Fill in deployment settings:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`

7. Add environment variables:

| Variable | Value |
|----------|-------|
| `VITE_API_BASE_URL` | `https://your-backend-url.onrender.com/api` |

8. Click **Deploy**
9. Wait for deployment to complete
10. Copy the auto-generated frontend URL

### Step 3: Update Backend CORS

Go back to Render backend settings and update:
- `API_CORS_ORIGINS` = Your Vercel frontend URL
- `FRONTEND_URL` = Your Vercel frontend URL

---

## 4. Notification Adapters (Optional)

### Email Notifications

To enable email notifications:

1. **Configure SMTP Provider** (e.g., Gmail, SendGrid, AWS SES)

2. Add to Render environment variables:
   ```
   EMAIL_ENABLED=true
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   EMAIL_FROM_ADDRESS=noreply@api-sentinel.com
   ```

3. For Gmail:
   - Enable "Less secure app access" or use App Passwords
   - Generate an App Password for your Gmail account

### Slack Notifications

To enable Slack notifications:

1. **Create Slack Webhook**:
   - Go to [api.slack.com/apps](https://api.slack.com/apps)
   - Create New App → From scratch
   - Name: "API Sentinel"
   - Choose your workspace
   - Go to "Incoming Webhooks" → Activate
   - Click "Add New Webhook to Workspace"
   - Copy the Webhook URL

2. Add to Render environment variables:
   ```
   SLACK_ENABLED=true
   SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
   ```

---

## 5. Database Initialization & Migrations

### First-Time Setup

On first deployment, the backend will automatically create all database tables via SQLAlchemy.

To manually verify:

```bash
# Connect to your database
psql your-connection-string

# List tables
\dt

# You should see: users, monitored_apis, monitoring_logs, notifications
```

---

## 6. Monitoring & Maintenance

### Health Checks

- Backend: `https://your-backend-url/health`
- Frontend: Navigate to `https://your-frontend-url` and check it loads

### Logs

**Render Backend Logs:**
- Go to Render dashboard → Select your service → Logs tab
- Check for startup errors or runtime issues

**Vercel Frontend Logs:**
- Go to Vercel dashboard → Select your project → Deployments
- Click the deployment and view logs

### Database Backups

- **Neon:** Automatic backups included in free tier
- **Supabase:** Automatic backups included in free tier

---

## 7. Scaling Considerations

### For Higher Load:

1. **Upgrade Neon/Supabase Plan**
   - Enables connection pooling
   - Better performance and reliability

2. **Upgrade Render Instance**
   - Move from Free to Starter or Pro
   - Enables always-on instances (no spin-down)

3. **Adjust Database Pool Size**
   - Increase `DATABASE_POOL_SIZE` in Render environment variables
   - Higher for more connections, lower for free tier

4. **Increase Monitoring Interval**
   - If free tier is slow, increase `MONITOR_WORKER_INTERVAL` from 60 to 300+ seconds
   - Balance between real-time monitoring and resource usage

---

## 8. Troubleshooting

### Backend won't start
- Check logs in Render dashboard
- Verify `DATABASE_URL` is correct
- Ensure `JWT_SECRET_KEY` is set

### Database connection refused
- Verify connection string from Neon/Supabase
- Check IP allowlist (Neon/Supabase may need to allow all IPs)

### Frontend API calls fail
- Check `VITE_API_BASE_URL` is correctly set
- Verify backend `API_CORS_ORIGINS` includes your frontend domain
- Check browser console for CORS errors

### Notifications not sending
- Enable debug logs: Set `LOG_LEVEL=DEBUG` temporarily
- Verify SMTP/Slack credentials in Render environment
- Check Render logs for adapter initialization messages

---

## 9. CI/CD Integration (Future)

For automated deployments:

1. **GitHub Actions**: Add workflow to run tests on push
2. **Render Autodeploy**: Enable auto-deploy on GitHub push
3. **Vercel Autodeploy**: Automatic on push to main branch

See `CI_CD_SETUP.md` for detailed instructions.

---

## 10. Local Testing

Before deploying to production, test locally with docker-compose:

```bash
# Copy env file
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Update backend DATABASE_URL to point to local postgres
# Update frontend VITE_API_BASE_URL to http://localhost:8000/api

# Start services
docker-compose up -d

# Access
# Frontend: http://localhost:5173
# Backend: http://localhost:8000
# Database: localhost:5432
```

---

## Summary

| Component | Provider | Status |
|-----------|----------|--------|
| Backend | Render | Deployed ✓ |
| Frontend | Vercel | Deployed ✓ |
| Database | Neon/Supabase | Deployed ✓ |
| Notifications | SMTP/Slack | Optional |

Your API Sentinel monitoring platform is now live!
