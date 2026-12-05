import pytest
from app import create_app


@pytest.fixture()
def client():
    app = create_app({
        "TESTING": True,
        "APP_MODE": "test",
        "SECRET_KEY": "test-secret-key-that-is-long-enough",
        "JWT_SECRET_KEY": "test-jwt-secret-that-is-long-enough",
        "DEMO_OTP": "123456",
        "RATELIMIT_ENABLED": False,
    })
    return app.test_client()


def register_and_verify(client):
    response = client.post("/api/auth/register", json={
        "full_name": "Test Citizen",
        "email": "citizen@example.com",
        "mobile": "9876543210",
        "password": "StrongPass123",
    })
    assert response.status_code == 201
    response = client.post("/api/auth/otp/verify", json={
        "identity": "citizen@example.com",
        "otp": "123456",
    })
    assert response.status_code == 200
    return response.get_json()["access_token"]


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_register_rejects_invalid_data(client):
    response = client.post("/api/auth/register", json={"email": "bad"})
    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_registration_verification_login_and_profile(client):
    token = register_and_verify(client)
    login = client.post("/api/auth/login", json={
        "identity": "citizen@example.com",
        "password": "StrongPass123",
    })
    assert login.status_code == 200
    profile = client.get("/api/citizens/me", headers={"Authorization": f"Bearer {token}"})
    assert profile.status_code == 200
    assert profile.get_json()["citizen"]["citizen_id"].startswith("CID-")


def test_duplicate_registration_is_rejected(client):
    register_and_verify(client)
    response = client.post("/api/auth/register", json={
        "full_name": "Another Citizen",
        "email": "citizen@example.com",
        "mobile": "9876543211",
        "password": "StrongPass123",
    })
    assert response.status_code == 409


def test_wrong_otp_is_rejected(client):
    client.post("/api/auth/register", json={
        "full_name": "Test Citizen",
        "email": "citizen@example.com",
        "mobile": "9876543210",
        "password": "StrongPass123",
    })
    response = client.post("/api/auth/otp/verify", json={
        "identity": "citizen@example.com", "otp": "000000"
    })
    assert response.status_code == 400


def test_protected_route_requires_token(client):
    response = client.get("/api/citizens/me")
    assert response.status_code == 401


def test_non_json_auth_request_is_rejected(client):
    response = client.post("/api/auth/register", data="not-json")
    assert response.status_code == 415


def test_production_mode_disables_demo_auth(client):
    app = create_app({"TESTING": True, "APP_MODE": "production"})
    response = app.test_client().post("/api/auth/register", json={})
    assert response.status_code == 503


def test_frontend_pages_render(client):
    for path in ["/", "/register", "/login", "/dashboard", "/documents", "/schemes", "/officer"]:
        response = client.get(path)
        assert response.status_code == 200, path
