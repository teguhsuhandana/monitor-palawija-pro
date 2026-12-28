from fastapi.testclient import TestClient
import main

client = TestClient(main.app)

def test_home_and_assets():
    assert client.get("/").status_code == 200
    assert client.get("/static/manifest.json").status_code == 200
    assert client.get("/static/sw.js").status_code == 200

def test_health_does_not_require_login():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["ok"] is True

def test_public_config_exposes_only_auth_public_url():
    response = client.get("/api/config")
    assert response.status_code == 200
    assert "auth_url" in response.json()
    assert "DATABASE_URL" not in response.text
    assert "secret" not in response.text.lower()

def test_private_api_requires_login():
    assert client.get("/api/dashboard").status_code == 401
    assert client.get("/api/export").status_code == 401
    assert client.get("/api/me").status_code == 401

def test_unknown_routes_are_not_found():
    assert client.get("/api/does-not-exist").status_code == 404
