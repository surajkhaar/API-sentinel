# Architecture Guide

This document describes the architecture and design decisions of API Sentinel.

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
│  React Single Page Application (SPA) with Vite build system    │
└────────────────────────────┬──────────────────────────────────┘
                             │
                    HTTPS / CORS enabled
                             │
┌────────────────────────────▼──────────────────────────────────┐
│                      API LAYER (FastAPI)                       │
│                                                                 │
│  ┌─ /health               (Health checks)                      │
│  ├─ /api/auth/            (Authentication & JWT)               │
│  ├─ /api/apis/            (CRUD for monitored APIs)            │
│  ├─ /api/monitoring/      (Monitoring logs & events)           │
│  ├─ /api/analytics/       (Dashboard metrics & trends)         │
│  └─ /api/notifications/   (Alert management)                   │
│                                                                 │
│  Middleware:                                                    │
│  - CORS for cross-origin requests                             │
│  - Request/Response logging                                    │
│  - Error handling                                              │
└────────────────────────────┬──────────────────────────────────┘
                             │
            ┌────────────────┴────────────────┐
            │                                 │
            ▼                                 ▼
      ┌──────────────┐             ┌──────────────────┐
      │ PostgreSQL   │             │  APScheduler     │
      │ Database     │             │  Background Job  │
      │              │             │  Service         │
      │ - Users      │             │                  │
      │ - APIs       │             │ Monitors:        │
      │ - Logs       │             │ - API Health     │
      │ - Alerts     │             │ - Response Time  │
      │              │             │ - Error Tracking │
      └──────────────┘             │ - Notifications  │
                                   └──────────────────┘
```

---

## Architectural Layers

### 1. Presentation Layer (Frontend)

**Technology:** React 18.2, Vite 5.0, Tailwind CSS

**Responsibilities:**
- User authentication (login/register)
- Dashboard visualization (charts, metrics)
- API management interface
- Notification display
- Form validation and submission

**Key Components:**
- `AuthContext`: Global authentication state management
- `ProtectedRoute`: Route guard for authenticated pages
- `axios` client: HTTP client with JWT interceptor
- `Recharts`: Data visualization library

**Routing:**
```
/login                  Public page
/register              Public page
/dashboard             Protected, shows analytics
/apis                  Protected, CRUD for monitored APIs
/logs                  Protected, view monitoring logs
/settings              Protected, user preferences
```

**State Management:**
- React Context API for authentication
- Local state for component-level data
- Axios for API communication
- localStorage for token persistence

### 2. Business Logic Layer (Backend Services)

**Technology:** FastAPI, Python 3.11

**Services:**

#### AuthService
- User registration with validation
- Password hashing with bcrypt
- JWT token generation and validation
- Session management

#### MonitoredAPIService
- CRUD operations for monitored endpoints
- Search, filter, and sort capabilities
- Health state tracking (healthy/warning/critical)
- Status aggregation and statistics

#### MonitoringService
- APScheduler-based background job execution
- HTTP request execution with timeout/retry logic
- Response time measurement
- Error tracking and logging
- Health state updates based on consecutive failures
- Notification triggering

#### NotificationService
- Create notifications in database
- Query unread/read notifications
- Mark notifications as read
- Route notifications to external adapters
- Support for email, Slack, and dashboard delivery

#### AnalyticsService
- Dashboard metrics calculation
- Time-series trend analysis
- Uptime percentage calculation
- Performance analytics

#### LoggingService
- Structured logging setup
- Environment-based log levels
- Contextual logging with extra fields

---

## Data Model

```sql
-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR UNIQUE NOT NULL,
    email VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Monitored APIs table
CREATE TABLE monitored_apis (
    id INTEGER PRIMARY KEY,
    owner_id INTEGER FOREIGN KEY,
    name VARCHAR NOT NULL,
    url VARCHAR NOT NULL,
    request_method VARCHAR DEFAULT 'GET',
    monitoring_interval INTEGER DEFAULT 60,
    is_active BOOLEAN DEFAULT true,
    health_state VARCHAR DEFAULT 'healthy',  -- healthy, warning, critical
    consecutive_failures INTEGER DEFAULT 0,
    last_status_code INTEGER,
    last_response_time FLOAT,
    last_error_message TEXT,
    last_checked_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Monitoring logs table
CREATE TABLE monitoring_logs (
    id INTEGER PRIMARY KEY,
    api_id INTEGER FOREIGN KEY,
    status_code INTEGER,
    success BOOLEAN,
    response_time FLOAT,
    error_message TEXT,
    checked_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (api_id) REFERENCES monitored_apis(id) ON DELETE CASCADE
);

-- Notifications table
CREATE TABLE notifications (
    id INTEGER PRIMARY KEY,
    user_id INTEGER FOREIGN KEY,
    api_id INTEGER FOREIGN KEY NULLABLE,
    title VARCHAR NOT NULL,
    message TEXT NOT NULL,
    severity VARCHAR DEFAULT 'warning',  -- info, warning, critical
    is_read BOOLEAN DEFAULT false,
    read_at TIMESTAMP NULLABLE,
    created_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (api_id) REFERENCES monitored_apis(id) ON DELETE CASCADE
);
```

### Relationships

```
User (1) ──── (Many) MonitoredAPI
User (1) ──── (Many) Notification
MonitoredAPI (1) ──── (Many) MonitoringLog
MonitoredAPI (1) ──── (Many) Notification
```

All cascading deletes enabled for data integrity.

---

## Authentication & Security

### JWT Token Flow

```
1. User submits credentials (register/login)
   ↓
2. Backend validates credentials
   ↓
3. Backend generates JWT token (signed with JWT_SECRET_KEY)
   ↓
4. Token sent to client
   ↓
5. Client stores token in localStorage
   ↓
6. Client includes token in Authorization header for subsequent requests
   ↓
7. Backend validates token signature and expiration
   ↓
8. If valid, process request; if invalid, return 401 Unauthorized
   ↓
9. Client catches 401, clears token, redirects to login
```

### Password Security

- Passwords hashed with bcrypt (salt + hash)
- Minimum strength validation (email-validator)
- Never store plaintext passwords
- Passwords sent over HTTPS in production

### Configuration Security

- Secrets stored in environment variables
- `JWT_SECRET_KEY` must be long and random in production
- Database credentials in env vars, not in code
- No secrets in version control (.env in .gitignore)

---

## Background Jobs (Monitoring)

### Scheduler Architecture

```
APScheduler (ThreadPoolExecutor)
    │
    ├─ Checks every MONITOR_WORKER_INTERVAL seconds
    │
    ├─ For each active monitored API:
    │  ├─ Execute HTTP request with timeout (10s)
    │  ├─ Measure response time
    │  ├─ Log result to database
    │  ├─ Update health state
    │  └─ Create notification if state changed
    │
    └─ Runs in background thread (non-blocking)
```

### Health State Logic

```python
if request_succeeded:
    consecutive_failures = 0
    health_state = "healthy"
else:
    consecutive_failures += 1
    if consecutive_failures >= 3:
        health_state = "critical"
    elif consecutive_failures >= 1:
        health_state = "warning"

# Create notification on state transitions
if first_failure or (consecutive_failures in [2, 3]):
    create_notification()
```

### Retry & Timeout

- Timeout: 10 seconds per request
- Retry: None built-in (relies on next scheduled check)
- Connection pool: 5-20 connections depending on environment
- Graceful degradation: One failed API doesn't block others

---

## Notification Adapters

### Adapter Pattern

```
NotificationService (Database)
    │
    ├─ DashboardAdapter (Always enabled)
    │  └─ Stores in database → UI displays
    │
    ├─ EmailAdapter (Optional)
    │  └─ Sends via SMTP if configured
    │
    └─ SlackAdapter (Optional)
       └─ Posts to webhook if configured
```

### Graceful Fallback

- If email not configured: Skipped silently
- If Slack webhook invalid: Skipped silently
- Dashboard notifications always work
- Errors logged but don't crash app

---

## API Design

### Principles

1. **RESTful**: Standard HTTP methods (GET, POST, PUT, PATCH, DELETE)
2. **Stateless**: Each request contains all needed context (JWT)
3. **Versioned in future**: Currently `/api/v1` can be added
4. **Consistent error responses**: Standard error JSON format
5. **Pagination ready**: Can add limit/offset to list endpoints

### Error Responses

```json
{
  "detail": "Error message",
  "status_code": 400,
  "error_code": "VALIDATION_ERROR"
}
```

### Status Codes

- `200`: OK - Request succeeded
- `201`: Created - Resource created
- `204`: No Content - Success with no body
- `400`: Bad Request - Invalid input
- `401`: Unauthorized - Missing/invalid token
- `403`: Forbidden - User not allowed
- `404`: Not Found - Resource doesn't exist
- `500`: Internal Server Error - Server error

---

## Performance Considerations

### Database

- **Connection pooling**: Reuses connections (5-20 pool size)
- **Indexes**: On user_id, api_id, created_at for fast queries
- **Lazy loading**: Only load related data when needed

### Frontend

- **Code splitting**: Routes lazy-loaded to reduce initial bundle
- **Gzip compression**: Assets compressed for smaller downloads
- **Browser caching**: Static assets cached with far-future expires

### Backend

- **Async I/O**: FastAPI handles concurrent requests efficiently
- **Background jobs**: APScheduler runs monitoring in separate thread
- **Caching**: Could be added for frequently accessed data
- **Database query optimization**: Use select() for specific columns

---

## Deployment Architecture

### Local Development

```
Docker Compose
├─ Backend (FastAPI on port 8000)
├─ Frontend (Vite on port 5173)
└─ PostgreSQL (on port 5432)
```

### Production

```
Internet
├─ Vercel (Frontend SPA)
├─ Render (Backend API)
└─ Neon/Supabase (PostgreSQL)
```

### Environment Configuration

| Aspect | Dev | Prod |
|--------|-----|------|
| APP_ENV | development | production |
| LOG_LEVEL | INFO | WARNING |
| DB_POOL_SIZE | 5 | 20 |
| SCHEDULER_INTERVAL | 15s | 60s+ |
| API_CORS_ORIGINS | localhost:5173 | vercel-domain |

---

## Scalability Path

### Current (Single Server)

- Single backend instance
- Single database
- Works for 10-100s of monitored APIs

### Phase 2 (Multiple Instances)

```
Load Balancer
├─ Backend Instance 1
├─ Backend Instance 2
└─ Backend Instance N

Shared:
├─ PostgreSQL (with connection pooling)
├─ Redis (for distributed cache)
└─ Message Queue (for job distribution)
```

### Phase 3 (Distributed Monitoring)

```
Backend
├─ API server (REST endpoints)
├─ Scheduler coordinator
└─ Message Queue (RabbitMQ/Redis)

Worker Pool
├─ Worker 1 (monitoring agent)
├─ Worker 2 (monitoring agent)
└─ Worker N (monitoring agent)
```

---

## Technology Choices & Rationale

| Component | Choice | Why |
|-----------|--------|-----|
| Frontend Framework | React | Large ecosystem, component reusability |
| Frontend Build Tool | Vite | Fast development, excellent HMR |
| Backend Framework | FastAPI | High performance, automatic API docs, type hints |
| Database | PostgreSQL | Reliable, ACID transactions, great tooling |
| Task Scheduler | APScheduler | Python-based, flexible scheduling |
| Authentication | JWT | Stateless, scalable, industry standard |
| CSS Framework | Tailwind | Utility-first, fast development |
| ORM | SQLAlchemy | Flexible, database-agnostic |
| Validation | Pydantic | Type-safe, excellent error messages |

---

## Testing Strategy (Future)

### Unit Tests

```python
# Backend
pytest tests/services/test_apis.py
pytest tests/auth/test_security.py

# Frontend
npm run test
```

### Integration Tests

```python
# Test full auth flow
# Test full API monitoring flow
# Test notification creation
```

### E2E Tests

```javascript
// Selenium or Playwright
// Test login → create API → verify monitoring
```

---

## Security Checklist

- [x] Passwords hashed with bcrypt
- [x] JWT tokens with expiration
- [x] CORS configured for allowed origins
- [x] Environment variables for secrets
- [x] SQL injection prevention (SQLAlchemy ORM)
- [x] XSS prevention (React escaping)
- [x] CSRF prevention (SPA with JWT)
- [ ] Rate limiting (to be added)
- [ ] API key authentication (future)
- [ ] Audit logging (future)

---

## Monitoring & Observability

### Logs

```
Backend:
- Startup/shutdown events
- Request/response logging
- Error logging with stack traces
- Monitoring service logs

Frontend:
- API requests/responses
- Authentication events
- Errors in console
```

### Metrics (Future)

- API response times
- Error rates
- Database query performance
- User activity

### Alerts (Currently Manual)

- Dashboard notifications
- Email alerts (when enabled)
- Slack webhooks (when configured)

---

## Code Organization Principles

1. **Separation of Concerns**: Services handle logic, routes handle HTTP
2. **DRY (Don't Repeat Yourself)**: Reusable utilities and components
3. **KISS (Keep It Simple)**: Avoid unnecessary abstraction
4. **Single Responsibility**: Each module has one reason to change
5. **Clear Naming**: Functions/variables clearly describe purpose

---

## Future Enhancements

1. **API Keys**: Allow users to create API keys for programmatic access
2. **Webhooks**: Send monitoring events to user-configured endpoints
3. **Custom Metrics**: Allow users to extract custom metrics from responses
4. **SLA Tracking**: Track uptime vs. SLA targets
5. **Distributed Monitoring**: Multiple monitoring agents in different regions
6. **Advanced Analytics**: ML-based anomaly detection
7. **Team Management**: Multi-user workspaces
8. **Mobile App**: Native iOS/Android apps
9. **GraphQL API**: Alongside REST API
10. **Real-time Updates**: WebSockets for live monitoring

---

## Additional Resources

- [Setup Guide](./SETUP.md) - Local development
- [Deployment Guide](./DEPLOYMENT.md) - Production deployment
- [API Endpoints](./docs/API_ENDPOINTS.md) - REST API reference
- [Roadmap](./ROADMAP.md) - Future features
