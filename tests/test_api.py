import json
import pytest
from fastapi.testclient import TestClient

from guardian.backend import main, event_logger


@pytest.fixture
def client(tmp_path, monkeypatch):
    policy_file = tmp_path / "default.json"
    log_file = tmp_path / "events.jsonl"

    policies = {
        "default": "deny",
        "applications": {
            "org.mozilla.firefox": {
                "network": "ask"
            },
            "org.gnome.calculator": {
                "network": "deny"
            }
        }
    }

    policy_file.write_text(json.dumps(policies))

    monkeypatch.setattr(main, "POLICY_FILE", policy_file)
    monkeypatch.setattr(event_logger, "LOG_FILE", log_file)

    return TestClient(main.app)


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_list_applications(client):
    response = client.get("/applications")

    assert response.status_code == 200
    assert "org.mozilla.firefox" in response.json()["applications"]


def test_get_application(client):
    response = client.get("/applications/org.mozilla.firefox")

    assert response.status_code == 200
    assert response.json()["permissions"]["network"] == "ask"


def test_unknown_application(client):
    response = client.get("/applications/unknown.app")

    assert response.status_code == 404


def test_update_application(client):
    response = client.put(
        "/applications/org.mozilla.firefox",
        json={
            "resource": "network",
            "decision": "allow"
        }
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "allow"


def test_invalid_permission_update(client):
    response = client.put(
        "/applications/org.mozilla.firefox",
        json={
            "resource": "network",
            "decision": "invalid"
        }
    )

    assert response.status_code == 422


def test_evaluate_and_log(client):
    response = client.post(
        "/evaluate",
        json={
            "app_id": "org.mozilla.firefox",
            "resource": "network"
        }
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "ask"

    events = client.get("/events").json()["events"]

    assert len(events) == 1
    assert events[0]["app_id"] == "org.mozilla.firefox"
    assert events[0]["decision"] == "ask"
