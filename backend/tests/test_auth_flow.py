import os
from pathlib import Path

from fastapi.testclient import TestClient

# Force isolated test DB before importing app modules.
TEST_DB_PATH = Path(__file__).resolve().parent / "test_auth_flow.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"
os.environ["SCHEDULER_ENABLED"] = "false"

from app.db.session import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.services.monitoring import monitoring_service  # noqa: E402


client = TestClient(app)


def setup_module():
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
    Base.metadata.create_all(bind=engine)


def teardown_module():
    Base.metadata.drop_all(bind=engine)
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


def test_register_rejects_too_long_password():
    payload = {
        "username": "longpassuser",
        "email": "longpass@example.com",
        "password": "a" * 73,
        "full_name": "Long Pass",
    }

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code in (400, 422)
    body = response.json()
    assert "password" in str(body).lower()
    assert "72" in str(body)


def test_register_login_and_me_flow():
    register_payload = {
        "username": "normaluser",
        "email": "normal@example.com",
        "password": "ValidPass123!",
        "full_name": "Normal User",
    }

    register_response = client.post("/api/auth/register", json=register_payload)
    assert register_response.status_code == 201
    registered_user = register_response.json()
    assert registered_user["email"] == "normal@example.com"

    login_response = client.post(
        "/api/auth/login",
        json={"email": "normal@example.com", "password": "ValidPass123!"},
    )
    assert login_response.status_code == 200
    token_payload = login_response.json()
    assert token_payload["token_type"] == "bearer"
    assert token_payload["access_token"]

    me_response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token_payload['access_token']}"},
    )
    assert me_response.status_code == 200
    me_payload = me_response.json()
    assert me_payload["email"] == "normal@example.com"


def test_create_monitored_api_persists_expected_status_code():
    register_payload = {
        "username": "apiowner",
        "email": "apiowner@example.com",
        "password": "ValidPass123!",
        "full_name": "API Owner",
    }

    register_response = client.post("/api/auth/register", json=register_payload)
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/auth/login",
        json={"email": "apiowner@example.com", "password": "ValidPass123!"},
    )
    assert login_response.status_code == 200
    access_token = login_response.json()["access_token"]

    create_response = client.post(
        "/api/apis",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "name": "Billing API",
            "url": "https://billing.example.com/health",
            "request_method": "GET",
            "expected_status_code": 204,
            "monitoring_interval": 120,
            "is_active": True,
        },
    )

    assert create_response.status_code == 201
    created_api = create_response.json()
    assert created_api["name"] == "Billing API"
    assert created_api["expected_status_code"] == 204
    assert created_api["monitoring_interval"] == 120
    assert created_api["is_active"] is True


def test_create_monitored_api_writes_log_and_updates_dashboard(monkeypatch):
    register_payload = {
        "username": "monitoruser",
        "email": "monitoruser@example.com",
        "password": "ValidPass123!",
        "full_name": "Monitor User",
    }

    register_response = client.post("/api/auth/register", json=register_payload)
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/auth/login",
        json={"email": "monitoruser@example.com", "password": "ValidPass123!"},
    )
    assert login_response.status_code == 200
    access_token = login_response.json()["access_token"]

    monkeypatch.setattr(
        monitoring_service,
        "_perform_request",
        lambda api: {
            "status_code": 503,
            "success": False,
            "response_time": 42.5,
            "error_message": "Service unavailable",
        },
    )

    create_response = client.post(
        "/api/apis",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "name": "Orders API",
            "url": "https://orders.example.com/health",
            "request_method": "GET",
            "expected_status_code": 200,
            "monitoring_interval": 60,
            "is_active": True,
        },
    )

    assert create_response.status_code == 201
    created_api = create_response.json()

    logs_response = client.get(
        "/api/monitoring/logs",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert logs_response.status_code == 200
    logs = logs_response.json()
    assert len(logs) == 1
    assert logs[0]["api_id"] == created_api["id"]
    assert logs[0]["status_code"] == 503
    assert logs[0]["response_time"] == 42.5
    assert logs[0]["success"] is False
    assert logs[0]["error_message"] == "Service unavailable"

    summary_response = client.get(
        "/api/analytics/summary",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert summary_response.status_code == 200
    summary = summary_response.json()
    assert summary["total_monitored_apis"] == 1
    assert summary["active_apis"] == 1
    assert summary["failed_apis"] == 1


def test_monitoring_failures_create_notifications_with_cooldown(monkeypatch):
    register_payload = {
        "username": "alertuser",
        "email": "alertuser@example.com",
        "password": "ValidPass123!",
        "full_name": "Alert User",
    }

    register_response = client.post("/api/auth/register", json=register_payload)
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/auth/login",
        json={"email": "alertuser@example.com", "password": "ValidPass123!"},
    )
    assert login_response.status_code == 200
    access_token = login_response.json()["access_token"]

    monkeypatch.setattr(
        monitoring_service,
        "_perform_request",
        lambda api: {
            "status_code": None,
            "success": False,
            "response_time": 11.1,
            "error_message": "timeout",
        },
    )

    create_response = client.post(
        "/api/apis",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "name": "Gateway API",
            "url": "https://gateway.example.com/health",
            "request_method": "GET",
            "expected_status_code": 200,
            "monitoring_interval": 60,
            "is_active": True,
        },
    )
    assert create_response.status_code == 201
    api_id = create_response.json()["id"]

    monitoring_service.check_api_now(api_id)
    monitoring_service.check_api_now(api_id)
    monitoring_service.check_api_now(api_id)

    notifications_response = client.get(
        "/api/notifications",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert notifications_response.status_code == 200
    notifications = notifications_response.json()
    assert len(notifications) == 3
    assert notifications[0]["is_read"] is False
    assert notifications[0]["api_id"] == api_id

    unread_count_response = client.get(
        "/api/notifications/unread-count",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert unread_count_response.status_code == 200
    assert unread_count_response.json()["count"] == 3

    mark_read_response = client.patch(
        f"/api/notifications/{notifications[0]['id']}/read",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert mark_read_response.status_code == 200
    assert mark_read_response.json()["is_read"] is True

    unread_count_after_read = client.get(
        "/api/notifications/unread-count",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert unread_count_after_read.json()["count"] == 2
