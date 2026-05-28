# API Endpoints Reference

Complete reference for all API Sentinel REST endpoints.

---

## Base URL

```
Development: http://localhost:8000/api
Production: https://your-backend-url.onrender.com/api
```

## Authentication

All endpoints except `/auth/register` and `/auth/login` require a Bearer token in the `Authorization` header:

```
Authorization: Bearer YOUR_JWT_TOKEN_HERE
```

---

## Authentication Endpoints

### Register New User

```http
POST /auth/register
Content-Type: application/json

{
  "username": "string (required, 3-50 chars)",
  "email": "string (required, valid email)",
  "password": "string (required, 8+ chars)",
  "full_name": "string (optional)"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "username": "username",
  "email": "user@example.com",
  "full_name": "Full Name",
  "is_active": true,
  "created_at": "2024-05-10T12:00:00"
}
```

**Errors:**
- `400 Bad Request` - Invalid input or username/email already exists
- `422 Unprocessable Entity` - Invalid email format

---

### Login

```http
POST /auth/login
Content-Type: application/json

{
  "username": "string (required)",
  "password": "string (required)"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Errors:**
- `401 Unauthorized` - Invalid credentials
- `400 Bad Request` - Missing fields

---

### Get Current User

```http
GET /auth/me
Authorization: Bearer TOKEN
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "username": "username",
  "email": "user@example.com",
  "full_name": "Full Name",
  "is_active": true,
  "created_at": "2024-05-10T12:00:00"
}
```

**Errors:**
- `401 Unauthorized` - Invalid or expired token

---

## Monitored APIs Endpoints

### List Monitored APIs

```http
GET /apis?search=&status=&is_active=&sort_by=created_at&limit=50&offset=0
Authorization: Bearer TOKEN
```

**Query Parameters:**
- `search` (string, optional) - Search by name or URL
- `status` (string, optional) - Filter by status: `healthy`, `warning`, `critical`
- `is_active` (boolean, optional) - Filter by active/inactive
- `sort_by` (string, optional) - Sort by: `created_at`, `response_time`, `failures`, `status`
- `limit` (integer, default: 50) - Results per page
- `offset` (integer, default: 0) - Pagination offset

**Response:** `200 OK`
```json
{
  "total": 8,
  "limit": 50,
  "offset": 0,
  "items": [
    {
      "id": 1,
      "owner_id": 1,
      "name": "Stripe API",
      "url": "https://api.stripe.com/v1/status",
      "request_method": "GET",
      "monitoring_interval": 60,
      "is_active": true,
      "health_state": "healthy",
      "consecutive_failures": 0,
      "last_status_code": 200,
      "last_response_time": 142.5,
      "last_error_message": null,
      "last_checked_at": "2024-05-10T12:30:00",
      "created_at": "2024-05-10T10:00:00",
      "updated_at": "2024-05-10T12:30:00"
    }
  ]
}
```

---

### Create Monitored API

```http
POST /apis
Content-Type: application/json
Authorization: Bearer TOKEN

{
  "name": "string (required, 1-255 chars)",
  "url": "string (required, valid URL)",
  "request_method": "string (optional, default: GET)",
  "monitoring_interval": "integer (optional, default: 60, min: 10, max: 3600)",
  "is_active": "boolean (optional, default: true)"
}
```

**Response:** `201 Created`
```json
{
  "id": 9,
  "owner_id": 1,
  "name": "My API",
  "url": "https://api.example.com/health",
  "request_method": "GET",
  "monitoring_interval": 60,
  "is_active": true,
  "health_state": "healthy",
  "consecutive_failures": 0,
  "last_status_code": null,
  "last_response_time": null,
  "last_error_message": null,
  "last_checked_at": null,
  "created_at": "2024-05-10T12:35:00",
  "updated_at": "2024-05-10T12:35:00"
}
```

**Errors:**
- `400 Bad Request` - Invalid input
- `409 Conflict` - API already being monitored

---

### Get Specific API

```http
GET /apis/{api_id}
Authorization: Bearer TOKEN
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "owner_id": 1,
  "name": "Stripe API",
  "url": "https://api.stripe.com/v1/status",
  "request_method": "GET",
  "monitoring_interval": 60,
  "is_active": true,
  "health_state": "healthy",
  "consecutive_failures": 0,
  "last_status_code": 200,
  "last_response_time": 142.5,
  "last_error_message": null,
  "last_checked_at": "2024-05-10T12:30:00",
  "created_at": "2024-05-10T10:00:00",
  "updated_at": "2024-05-10T12:30:00"
}
```

**Errors:**
- `404 Not Found` - API not found

---

### Update API

```http
PUT /apis/{api_id}
Content-Type: application/json
Authorization: Bearer TOKEN

{
  "name": "string (optional)",
  "url": "string (optional)",
  "request_method": "string (optional)",
  "monitoring_interval": "integer (optional)",
  "is_active": "boolean (optional)"
}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "owner_id": 1,
  "name": "Updated Name",
  "url": "https://api.stripe.com/v1/status",
  "request_method": "GET",
  "monitoring_interval": 120,
  "is_active": true,
  "health_state": "healthy",
  "consecutive_failures": 0,
  "last_status_code": 200,
  "last_response_time": 142.5,
  "last_error_message": null,
  "last_checked_at": "2024-05-10T12:30:00",
  "created_at": "2024-05-10T10:00:00",
  "updated_at": "2024-05-10T12:35:00"
}
```

---

### Partially Update API

```http
PATCH /apis/{api_id}
Content-Type: application/json
Authorization: Bearer TOKEN

{
  "is_active": false
}
```

**Response:** `200 OK`

---

### Delete API

```http
DELETE /apis/{api_id}
Authorization: Bearer TOKEN
```

**Response:** `204 No Content`

**Errors:**
- `404 Not Found` - API not found

---

## Monitoring Logs Endpoints

### List Monitoring Logs

```http
GET /monitoring/logs?api_id=1&limit=50&offset=0
Authorization: Bearer TOKEN
```

**Query Parameters:**
- `api_id` (integer, optional) - Filter by monitored API
- `limit` (integer, default: 50) - Results per page
- `offset` (integer, default: 0) - Pagination offset

**Response:** `200 OK`
```json
{
  "total": 150,
  "limit": 50,
  "offset": 0,
  "items": [
    {
      "id": 1000,
      "api_id": 1,
      "status_code": 200,
      "success": true,
      "response_time": 142.5,
      "error_message": null,
      "checked_at": "2024-05-10T12:30:00"
    },
    {
      "id": 999,
      "api_id": 1,
      "status_code": null,
      "success": false,
      "response_time": null,
      "error_message": "Connection timeout after 10s",
      "checked_at": "2024-05-10T12:29:00"
    }
  ]
}
```

---

## Analytics Endpoints

### Get Dashboard Summary

```http
GET /analytics/summary
Authorization: Bearer TOKEN
```

**Response:** `200 OK`
```json
{
  "total_apis": 8,
  "active_apis": 7,
  "failed_apis": 1,
  "average_response_time": 245.3,
  "uptime_percentage": 99.8,
  "healthy": 7,
  "warning": 1,
  "critical": 0
}
```

---

### Get Trends

```http
GET /analytics/trends?days=7
Authorization: Bearer TOKEN
```

**Query Parameters:**
- `days` (integer, optional, default: 7) - Number of days to analyze: `7` or `30`

**Response:** `200 OK`
```json
{
  "period_days": 7,
  "response_time_trend": [
    {
      "date": "2024-05-04",
      "average_response_time": 240.0,
      "p50": 200.0,
      "p95": 400.0,
      "p99": 500.0
    },
    {
      "date": "2024-05-05",
      "average_response_time": 250.0,
      "p50": 210.0,
      "p95": 420.0,
      "p99": 520.0
    }
  ],
  "uptime_trend": [
    {
      "date": "2024-05-04",
      "uptime_percentage": 99.7
    },
    {
      "date": "2024-05-05",
      "uptime_percentage": 99.9
    }
  ]
}
```

---

## Notifications Endpoints

### Get Notifications

```http
GET /notifications?is_read=false&limit=50&offset=0
Authorization: Bearer TOKEN
```

**Query Parameters:**
- `is_read` (boolean, optional) - Filter by read status
- `limit` (integer, default: 50)
- `offset` (integer, default: 0)

**Response:** `200 OK`
```json
{
  "total": 12,
  "limit": 50,
  "offset": 0,
  "items": [
    {
      "id": 100,
      "user_id": 1,
      "api_id": 5,
      "title": "API Down",
      "message": "OpenWeather API is down (3 consecutive failures)",
      "severity": "critical",
      "is_read": false,
      "read_at": null,
      "created_at": "2024-05-10T12:25:00"
    }
  ]
}
```

---

### Mark Notification as Read

```http
PATCH /notifications/{notification_id}
Content-Type: application/json
Authorization: Bearer TOKEN

{
  "is_read": true
}
```

**Response:** `200 OK`
```json
{
  "id": 100,
  "user_id": 1,
  "api_id": 5,
  "title": "API Down",
  "message": "OpenWeather API is down (3 consecutive failures)",
  "severity": "critical",
  "is_read": true,
  "read_at": "2024-05-10T12:35:00",
  "created_at": "2024-05-10T12:25:00"
}
```

---

### Delete Notification

```http
DELETE /notifications/{notification_id}
Authorization: Bearer TOKEN
```

**Response:** `204 No Content`

---

## Health Check Endpoints

### Basic Health Check

```http
GET /health
```

**Response:** `200 OK`
```json
{
  "status": "ok",
  "database": "connected",
  "scheduler": "running"
}
```

---

### Kubernetes-style Health Check

```http
GET /healthz
```

**Response:** `200 OK` or `503 Service Unavailable`

---

### Readiness Probe

```http
GET /ready
```

**Response:** `200 OK` if service is ready, `503 Service Unavailable` if not

---

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error description",
  "status_code": 400,
  "error_code": "ERROR_TYPE"
}
```

### Common Errors

- `400 Bad Request` - Invalid input or request format
- `401 Unauthorized` - Missing or invalid authentication token
- `403 Forbidden` - User lacks permission
- `404 Not Found` - Resource doesn't exist
- `409 Conflict` - Resource conflict (e.g., duplicate)
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error

---

## Rate Limiting (Future)

Rate limiting will be implemented in Phase 3:

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1620000000
```

---

## Pagination

All list endpoints support pagination:

```
GET /apis?limit=50&offset=0
```

Response includes pagination metadata:

```json
{
  "total": 200,
  "limit": 50,
  "offset": 0,
  "items": [...]
}
```

---

## Sorting

List endpoints support sorting via `sort_by` parameter:

```
GET /apis?sort_by=created_at
```

Available sort fields:
- `created_at` - Creation timestamp
- `updated_at` - Last update timestamp
- `response_time` - Average response time
- `name` - API name
- `status` - Health status

---

## Example Requests

### Create and monitor an API

```bash
# 1. Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "email": "demo@example.com",
    "password": "securepass123"
  }'

# 2. Login
TOKEN=$(curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "password": "securepass123"
  }' | jq -r '.access_token')

# 3. Create API to monitor
curl -X POST http://localhost:8000/api/apis \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "GitHub API",
    "url": "https://api.github.com/status",
    "request_method": "GET",
    "monitoring_interval": 60,
    "is_active": true
  }'

# 4. Get dashboard summary
curl -X GET http://localhost:8000/api/analytics/summary \
  -H "Authorization: Bearer $TOKEN"

# 5. Get notifications
curl -X GET http://localhost:8000/api/notifications \
  -H "Authorization: Bearer $TOKEN"
```

---

## Interactive Documentation

For interactive testing of all endpoints:

- **Swagger UI:** `/docs`
- **ReDoc:** `/redoc`

Example:
```
http://localhost:8000/docs
```

---

## Changelog

### v1.0.0 (Current)
- All core endpoints implemented
- JWT authentication
- Complete monitoring workflow
- Analytics and notifications

---

## Support

For API support:
- 📖 See [Architecture Guide](../ARCHITECTURE.md)
- 💬 Open GitHub issue
- 📧 Email support team
