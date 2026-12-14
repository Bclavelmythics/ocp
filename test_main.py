from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_index():
    response = client.get("/")
    assert response.status_code == 200
    assert "version" in response.json()


def test_healthz():
    assert client.get("/healthz").json() == {"status": "ok"}
