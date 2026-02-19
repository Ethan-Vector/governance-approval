from fastapi.testclient import TestClient

from governance_approval.api.server import app

client = TestClient(app)


def test_health() -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_create_request_validation_error() -> None:
    r = client.post(
        "/requests",
        json={
            "request_id": "r1",
            "requester": "alice",
            "role": "requester",
            "tool": "",
            "action": "plan",
            "boundary": "read-only",
        },
    )
    assert r.status_code == 422
