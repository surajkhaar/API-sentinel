# Local Development Setup

This guide explains how to set up API Sentinel for local development.

## Prerequisites

- **Node.js** 20+ (for frontend)
- **Python** 3.11+ (for backend)
- **PostgreSQL** 15+ (for database)
- **Git** (for version control)

### Quick Check

```bash
node --version      # Should be v20+
npm --version       # Should be 10+
python --version    # Should be 3.11+
psql --version      # Should be 15+
```

---

## Option 1: Local Development (No Docker)

### Step 1: Clone Repository

```bash
git clone <your-repo-url> api-sentinel
cd api-sentinel
```

### Step 2: Create Python Virtual Environment

```bash
cd backend
python -m venv .venv

# On macOS/Linux:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate
```

### Step 3: Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup Backend Environment

```bash
# Copy example environment
cp .env.example .env

# Edit .env with your local database settings
# Ensure DATABASE_URL points to your local PostgreSQL:
# DATABASE_URL=postgresql://postgres:password@localhost:5432/api_sentinel_dev
```

### Step 5: Create Database

```bash
# Using psql
psql -U postgres -c "CREATE DATABASE api_sentinel_dev;"

# Or in PostgreSQL GUI (pgAdmin, DBeaver, etc.)
# Create a database named: api_sentinel_dev
```

### Step 6: Start Backend

```bash
# Still in backend directory with venv activated
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend should start at: `http://localhost:8000`
API docs available at: `http://localhost:8000/docs`

### Step 7: Setup Frontend

In a new terminal:

```bash
cd frontend
npm install
```

### Step 8: Create Frontend Environment

```bash
# Copy example environment
cp .env.example .env

# Verify VITE_API_BASE_URL is set to:
# VITE_API_BASE_URL=http://localhost:8000/api
```

### Step 9: Start Frontend Dev Server

```bash
npm run dev
```

Frontend should start at: `http://localhost:5173`

### Step 10: Access Application

1. Open browser to `http://localhost:5173`
2. Register a new account
3. Start creating monitored APIs
4. View dashboard, logs, and notifications

---

## Option 2: Docker Development (Recommended)

### Step 1: Clone Repository

```bash
git clone <your-repo-url> api-sentinel
cd api-sentinel
```

### Step 2: Create Environment File

```bash
# Copy example environment
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### Step 3: Update Environment Variables

**backend/.env:**
```env
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/api_sentinel_dev
FRONTEND_URL=http://localhost:5173
```

### Step 4: Start Services

```bash
# Start all services in background
docker-compose up -d

# Or view logs in real-time
docker-compose up

# Stop services
docker-compose down
```

### Step 5: Access Application

- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Database:** localhost:5432 (use pgAdmin or your favorite client)

### Step 6: View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Step 7: Stop Services

```bash
docker-compose down

# Remove volumes (delete database)
docker-compose down -v
```

---

## Database Management

### Connect to Database

```bash
# Using psql
psql postgresql://postgres:postgres@localhost:5432/api_sentinel_dev

# Or with GUI tools:
# - pgAdmin (http://localhost:5050 if added to docker-compose)
# - DBeaver
# - DataGrip
```

### View Tables

```sql
\dt                              -- List tables
\d users                         -- Describe users table
SELECT * FROM users;            -- View users
SELECT * FROM monitored_apis;   -- View monitored APIs
SELECT * FROM monitoring_logs;  -- View monitoring logs
SELECT * FROM notifications;    -- View notifications
```

### Reset Database

```bash
# With docker-compose
docker-compose down -v
docker-compose up -d

# Manually
psql -U postgres -c "DROP DATABASE api_sentinel_dev;"
psql -U postgres -c "CREATE DATABASE api_sentinel_dev;"
```

---

## Backend Development

### Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI app entry point
│   ├── models.py               # SQLAlchemy models
│   ├── core/
│   │   └── config.py          # Environment configuration
│   ├── auth/
│   │   └── security.py        # JWT & password hashing
│   ├── dependencies/
│   │   └── auth.py            # Dependency injection
│   ├── schemas/               # Pydantic validation schemas
│   ├── services/              # Business logic
│   │   ├── auth.py
│   │   ├── apis.py
│   │   ├── monitoring.py
│   │   ├── analytics.py
│   │   ├── notifications.py
│   │   └── logging.py
│   ├── routes/                # API endpoints
│   │   ├── auth.py
│   │   ├── apis.py
│   │   ├── monitoring.py
│   │   ├── analytics.py
│   │   ├── notifications.py
│   │   └── health.py
│   ├── notifications/         # Notification adapters
│   │   └── adapters.py
│   └── db/
│       └── session.py         # Database session management
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
└── Dockerfile                # Production container
```

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest

# With coverage
pytest --cov=app

# Specific test file
pytest tests/test_auth.py

# Specific test
pytest tests/test_auth.py::test_register
```

### Code Quality

```bash
# Format code with black
black app

# Lint with flake8
flake8 app

# Type check with mypy
mypy app
```

---

## Frontend Development

### Project Structure

```
frontend/
├── src/
│   ├── main.jsx              # React entry point
│   ├── App.jsx               # Route definitions
│   ├── index.css             # Global styles
│   ├── context/
│   │   └── AuthContext.jsx  # Authentication state
│   ├── api/
│   │   └── client.js        # Axios instance
│   ├── pages/               # Route pages
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   ├── Dashboard.jsx
│   │   ├── ApiManagement.jsx
│   │   ├── Logs.jsx
│   │   └── Settings.jsx
│   └── components/          # Reusable components
│       ├── AppShell.jsx
│       ├── NotificationBell.jsx
│       ├── Modal.jsx
│       ├── FormField.jsx
│       ├── Badge.jsx
│       └── Skeletons.jsx
├── vite.config.js           # Vite configuration
├── tailwind.config.js       # Tailwind CSS config
├── .env.example            # Environment template
├── Dockerfile              # Production container
├── Dockerfile.dev          # Development container
└── nginx.conf              # Production nginx config
```

### Build Commands

```bash
# Development server (with hot reload)
npm run dev

# Production build
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint

# Type check (if TypeScript added)
npm run type-check
```

### Environment Variables

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

This is automatically used by the Axios client for all API calls.

---

## API Documentation

### Authentication

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }'
```

### Protected Routes

All endpoints under `/api/` (except auth) require Bearer token:

```bash
curl -X GET http://localhost:8000/api/apis \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Interactive Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Debugging

### Backend

```python
# Add debug logging
import logging
logger = logging.getLogger(__name__)
logger.debug(f"Debug message: {variable}")

# Breakpoint debugging
import pdb; pdb.set_trace()

# Or use debugpy for IDE integration
import debugpy
debugpy.listen(("0.0.0.0", 5678))
debugpy.wait_for_client()
```

### Frontend

```javascript
// Console logging
console.log("Debug:", variable);
console.error("Error:", error);

// Debugger statement
debugger;

// React DevTools browser extension
// Download from: https://react.dev/learn/react-developer-tools
```

---

## Common Issues

### Backend won't start

```bash
# Check if port 8000 is in use
lsof -i :8000

# Kill process using port 8000
kill -9 <PID>

# Start on different port
python -m uvicorn app.main:app --reload --port 8001
```

### Frontend won't connect to backend

- Check `VITE_API_BASE_URL` in `frontend/.env`
- Verify backend is running on `http://localhost:8000`
- Check browser console for CORS errors
- Verify backend `API_CORS_ORIGINS` includes `http://localhost:5173`

### Database connection fails

```bash
# Test PostgreSQL connection
psql postgresql://postgres:postgres@localhost:5432/api_sentinel_dev

# Verify DATABASE_URL in .env is correct
cat backend/.env | grep DATABASE_URL

# Recreate database
psql -U postgres -c "DROP DATABASE api_sentinel_dev;"
psql -U postgres -c "CREATE DATABASE api_sentinel_dev;"
```

### Port already in use

```bash
# Find process using port
lsof -i :8000    # Backend
lsof -i :5173    # Frontend
lsof -i :5432    # Database

# Kill process
kill -9 <PID>
```

---

## Tips & Tricks

### Database GUI Tools

- **pgAdmin** (Web UI): Free and comprehensive
- **DBeaver** (Desktop): Rich UI with many features
- **DataGrip** (IDE): JetBrains IDE plugin

### VSCode Extensions

- **Python**: ms-python.python
- **Pylance**: ms-python.vscode-pylance
- **ES7+ React/Redux/React-Native**: dsznajder.es7-react-js-snippets
- **Tailwind CSS IntelliSense**: bradlc.vscode-tailwindcss
- **REST Client**: humao.rest-client

### Useful Commands

```bash
# Watch backend changes
npm run dev                    # Frontend auto-reload
# Backend auto-reload with:   uvicorn app.main:app --reload

# Clear node_modules cache
rm -rf frontend/node_modules
npm install

# Clear Python cache
find backend -type d -name __pycache__ -exec rm -r {} +

# Reset frontend build
rm -rf frontend/dist
npm run build
```

---

## Next Steps

1. Read the [Architecture Guide](./ARCHITECTURE.md)
2. Check the [Deployment Guide](./DEPLOYMENT.md) for production setup
3. Review the [API Endpoints](./docs/API_ENDPOINTS.md) documentation
4. Explore the [Project Roadmap](./ROADMAP.md) for future features

---

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review backend logs: `docker-compose logs backend`
3. Check frontend console: Browser DevTools → Console tab
4. Check database: Query tables directly with `psql`
5. Open an issue with error details and reproduction steps

Happy developing!
