
import json
import os
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_FILE = Path(os.environ.get("AEGIS_EVENT_LOG", PROJECT_ROOT / "logs" / "security_events.jsonl"))


def record_event(app_id: str, resource: str, decision: str):
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "app_id": app_id,
        "resource": resource,
        "decision": decision
    }

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    return event


def read_events():
    if not LOG_FILE.exists():
        return []

    with LOG_FILE.open(encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]
