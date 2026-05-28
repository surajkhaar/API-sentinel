# API Sentinel 🔍

**Production-ready API monitoring and alerting platform**

Monitor your APIs in real-time, track performance metrics, and get notified instantly when things go wrong.

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-00a393?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.2+-61DAFB?logo=react)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-336791?logo=postgresql)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## Features

✅ **Real-time Monitoring** - Check API health every 15-60 seconds
✅ **Smart Alerting** - Get notified on first failure and consecutive failures
✅ **Performance Tracking** - Monitor response times and identify bottlenecks
✅ **Beautiful Dashboard** - Visualize metrics with charts and trends
✅ **Multi-Channel Notifications** - Dashboard, Email, Slack, and webhooks
✅ **Search & Filter** - Find APIs quickly by status, name, or URL
✅ **Production Ready** - Deployable to Render, Vercel, and Neon in minutes
✅ **Scalable Architecture** - Modular services and background jobs

---

## Quick Start

### Prerequisites

- **Node.js** 20+ (frontend)
- **Python** 3.11+ (backend)
- **PostgreSQL** 15+ (database)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/api-sentinel.git
cd api-sentinel
```

### 2. Setup with Docker (Recommended)

```bash
# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start all services
docker-compose up -d

# Access
# Frontend: http://localhost:5173
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### 3. Setup Locally (Without Docker)

**Backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your PostgreSQL credentials
python -m uvicorn app.main:app --reload
```

**Frontend (in new terminal):**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

**Access:** http://localhost:5173

### 4. Create Your First API Monitor

1. Register a new account
2. Click "Create New API"
3. Enter URL to monitor (e.g., https://api.example.com/health)
4. Set monitoring interval (15-3600 seconds)
5. Click "Save"
6. View results in Dashboard

---

## Deployment

### Deploy to Production in 5 Minutes

**Backend (Render):**
1. Connect GitHub to Render
2. Click "New Web Service"
3. Set root directory to `backend`
4. Add environment variables
5. Deploy!

**Frontend (Vercel):**
1. Connect GitHub to Vercel
2. Click "Add New Project"
3. Set root directory to `frontend`
4. Add environment variables
5. Deploy!

**Database (Neon or Supabase):**
1. Create account and database
2. Copy connection string
3. Set in backend environment

📖 **See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed production setup**

---

## Documentation

- 📖 [Setup Guide](./SETUP.md) - Local development with Docker or bare metal
- 📖 [Deployment Guide](./DEPLOYMENT.md) - Production deployment to Render/Vercel/Neon
- 📖 [Architecture Guide](./ARCHITECTURE.md) - System design and technology choices
- 📖 [API Reference](./docs/API_ENDPOINTS.md) - REST API documentation
- 🗺️ [Roadmap](./ROADMAP.md) - Future features and enhancements

---

## Project Structure

```
api-sentinel/
├── backend/                      # FastAPI backend
│   ├── app/
│   │   ├── main.py             # Application entry point
│   │   ├── models.py           # Database models
│   │   ├── core/config.py      # Environment configuration
│   │   ├── services/           # Business logic
│   │   ├── routes/             # HTTP endpoints
│   │   ├── auth/               # Authentication
│   │   ├── notifications/      # Notification adapters
│   │   └── db/                 # Database setup
│   ├── Dockerfile              # Production container
│   ├── requirements.txt        # Python dependencies
│   └── .env.example           # Environment template
│
├── frontend/                     # React frontend
│   ├── src/
│   │   ├── App.jsx            # Route definitions
│   │   ├── context/           # State management
│   │   ├── pages/             # Route pages
│   │   ├── components/        # Reusable components
│   │   └── api/               # HTTP client
│   ├── Dockerfile             # Production container
│   ├── Dockerfile.dev         # Development container
│   ├── nginx.conf             # Production web server
│   ├── vite.config.js        # Build configuration
│   └── .env.example          # Environment template
│
├── docker-compose.yml          # Local development setup
├── README.md                   # This file
├── SETUP.md                    # Local development guide
├── DEPLOYMENT.md               # Production deployment guide
├── ARCHITECTURE.md             # System design
└── LICENSE                     # MIT License
```

---

## Technology Stack

### Backend
- **FastAPI** - Modern web framework with auto API docs
- **SQLAlchemy** - ORM for database operations
- **PostgreSQL** - Reliable relational database
- **APScheduler** - Background job scheduling
- **Pydantic** - Data validation
- **JWT** - Secure authentication

### Frontend
- **React 18** - UI library with hooks
- **Vite 5** - Lightning-fast build tool
- **Tailwind CSS** - Utility-first styling
- **Recharts** - Chart components
- **Axios** - HTTP client
- **React Router** - Client-side routing

### Infrastructure
- **Docker** - Container runtime
- **Render** - Backend hosting
- **Vercel** - Frontend hosting
- **Neon/Supabase** - Managed PostgreSQL

---

## Health Checks

The backend provides health check endpoints for deployment monitoring:

```bash
# Basic health
curl http://localhost:8000/health

# Kubernetes-style health
curl http://localhost:8000/healthz

# Readiness probe
curl http://localhost:8000/ready
```

---

## Notification Adapters

API Sentinel supports multiple notification channels:

- **Dashboard** - Notifications in UI bell icon (always enabled)
- **Email** - SMTP configuration for email alerts (optional)
- **Slack** - Webhook integration for Slack messages (optional)

Configure in `.env`:
```env
EMAIL_ENABLED=true
SLACK_ENABLED=true
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

---

## Security

- ✅ Passwords hashed with bcrypt
- ✅ JWT tokens with configurable expiration
- ✅ CORS configured for allowed origins
- ✅ SQL injection prevention via ORM
- ✅ XSS prevention via React escaping
- ✅ Environment variable secrets (no hardcoding)
- 🔜 Rate limiting (planned)
- 🔜 Audit logging (planned)

---

## Performance Tips

- Increase `MONITOR_WORKER_INTERVAL` for lighter database load
- Upgrade `DATABASE_POOL_SIZE` for concurrent connections
- Enable Gzip compression (automatic with nginx)
- Use database connection pooling (automatic)
- Consider Redis caching for frequently accessed data

---

## Troubleshooting

### Backend won't start
```bash
# Check if port is in use
lsof -i :8000

# Verify PostgreSQL is running
psql postgresql://postgres@localhost/postgres

# Check environment variables
cat backend/.env
```

### Frontend can't reach backend
- Verify `VITE_API_BASE_URL` in `frontend/.env`
- Check backend is running on port 8000
- Verify `API_CORS_ORIGINS` includes frontend URL
- Check browser console for CORS errors

### Database errors
```bash
# Recreate database
psql -U postgres -c "DROP DATABASE api_sentinel_dev;"
psql -U postgres -c "CREATE DATABASE api_sentinel_dev;"
```

See [SETUP.md](./SETUP.md) for more detailed troubleshooting.

---

## Roadmap

### Phase 1 ✅
- [x] JWT authentication
- [x] Monitor API CRUD
- [x] Background monitoring scheduler
- [x] Dashboard with analytics

### Phase 2 ✅
- [x] Notifications system
- [x] Health state tracking
- [x] Search/filter/sort
- [x] Notification adapters

### Phase 3 (Planned)
- [ ] Advanced analytics with anomaly detection
- [ ] API key authentication
- [ ] Webhooks for custom integrations
- [ ] SLA tracking and reporting
- [ ] Multi-region monitoring
- [ ] Team management
- [ ] Mobile app
- [ ] GraphQL API
- [ ] Real-time WebSockets

See [ROADMAP.md](./ROADMAP.md) for detailed future plans.

---

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Commit and push
5. Open a Pull Request

---

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

---

## Acknowledgments

Built with FastAPI, React, Tailwind CSS, PostgreSQL, Docker, and deployed on Render/Vercel/Neon.

---

<div align="center">

**Made with ❤️ by [Your Name](https://github.com/yourusername)**

[⭐ Star this repo if you find it useful!](https://github.com/yourusername/api-sentinel/stargazers)

</div>
