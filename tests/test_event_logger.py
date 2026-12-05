
import json

from guardian.backend import event_logger


def test_record_event(tmp_path, monkeypatch):
    log_file = tmp_path / "security_events.jsonl"
    monkeypatch.setattr(event_logger, "LOG_FILE", log_file)

    event = event_logger.record_event(
        "org.mozilla.firefox",
        "network",
        "ask"
    )

    assert event["app_id"] == "org.mozilla.firefox"
    assert event["resource"] == "network"
    assert event["decision"] == "ask"
    assert log_file.exists()


def test_read_events(tmp_path, monkeypatch):
    log_file = tmp_path / "security_events.jsonl"
    monkeypatch.setattr(event_logger, "LOG_FILE", log_file)

    event_logger.record_event("firefox", "network", "ask")
    events = event_logger.read_events()

    assert len(events) == 1
    assert events[0]["decision"] == "ask"


def test_empty_log(tmp_path, monkeypatch):
    log_file = tmp_path / "security_events.jsonl"
    monkeypatch.setattr(event_logger, "LOG_FILE", log_file)

    assert event_logger.read_events() == []
