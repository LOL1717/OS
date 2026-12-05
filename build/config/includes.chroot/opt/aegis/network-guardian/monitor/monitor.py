import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import psutil


LOG_FILE = Path(
    os.environ.get(
        "AEGIS_NETWORK_LOG",
        "/var/log/aegis-network-guardian/events.jsonl"
    )
)


def collect_network_stats():
    interfaces = psutil.net_io_counters(pernic=True)

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "interfaces": {
            name: {
                "bytes_sent": stats.bytes_sent,
                "bytes_received": stats.bytes_recv,
                "packets_sent": stats.packets_sent,
                "packets_received": stats.packets_recv,
                "errors_in": stats.errin,
                "errors_out": stats.errout,
                "dropped_in": stats.dropin,
                "dropped_out": stats.dropout
            }
            for name, stats in interfaces.items()
        }
    }


def main():
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    print("AEGIS Network Guardian started.", flush=True)

    while True:
        event = collect_network_stats()

        with LOG_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event) + "\n")

        time.sleep(10)


if __name__ == "__main__":
    main()
