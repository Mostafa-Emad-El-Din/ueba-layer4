"""Generate deterministic synthetic ECS events as NDJSON for offline testing."""

from __future__ import annotations

import argparse
import json
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from ueba.ecs_fields import (
    DESTINATION_BYTES,
    DESTINATION_IP,
    DESTINATION_PORT,
    EVENT_ACTION,
    EVENT_CATEGORY,
    EVENT_DATASET,
    EVENT_OUTCOME,
    EVENT_TYPE,
    HOST_IP,
    HOST_NAME,
    NETWORK_BYTES,
    NETWORK_DIRECTION,
    NETWORK_PROTOCOL,
    PROCESS_COMMAND_LINE,
    PROCESS_EXECUTABLE,
    PROCESS_NAME,
    PROCESS_PARENT_NAME,
    PROCESS_PID,
    SOURCE_BYTES,
    SOURCE_IP,
    SOURCE_PORT,
    TIMESTAMP,
    USER_DOMAIN,
    USER_NAME,
)

USERS = ["jdoe", "asmith", "mbrown", "klee", "svc_backup"]
HOSTS = [
    ("wkstn-01", "10.10.1.11"),
    ("wkstn-02", "10.10.1.12"),
    ("srv-ad-01", "10.10.2.10"),
    ("srv-app-01", "10.10.2.20"),
    ("srv-db-01", "10.10.2.30"),
]
COMMON_PROCESSES = [
    ("chrome.exe", "explorer.exe", "C:\\Program Files\\Google\\Chrome\\chrome.exe"),
    ("outlook.exe", "explorer.exe", "C:\\Program Files\\Microsoft Office\\outlook.exe"),
    ("python.exe", "bash", "/usr/bin/python3"),
    ("sshd", "systemd", "/usr/sbin/sshd"),
]
STANDARD_PORTS = [80, 443, 22, 389, 445]


def generate_events(seed: int = 42, count: int = 300) -> list[dict[str, Any]]:
    """Generate deterministic synthetic ECS events across auth, process, and network."""
    rng = random.Random(seed)
    base_time = datetime(2026, 11, 20, 8, 0, 0, tzinfo=UTC)
    events: list[dict[str, Any]] = []

    for i in range(count):
        ts = base_time + timedelta(seconds=i * 120 + rng.randint(0, 59))
        user = rng.choice(USERS)
        host_name, host_ip = rng.choice(HOSTS)
        category = rng.choice(["authentication", "process", "network"])

        doc: dict[str, Any] = {
            TIMESTAMP: ts.isoformat(),
            EVENT_CATEGORY: category,
            EVENT_DATASET: f"sample.{category}",
            USER_NAME: user,
            USER_DOMAIN: "CORP",
            HOST_NAME: host_name,
            HOST_IP: host_ip,
        }

        if category == "authentication":
            failed = rng.random() < 0.15
            doc[EVENT_TYPE] = "start"
            doc[EVENT_ACTION] = "logged-in" if not failed else "logon-failed"
            doc[EVENT_OUTCOME] = "failure" if failed else "success"
            doc[SOURCE_IP] = f"192.0.2.{rng.randint(10, 40)}"
            doc[SOURCE_PORT] = rng.randint(40000, 65000)
        elif category == "process":
            proc_name, parent_name, exe = rng.choice(COMMON_PROCESSES)
            doc[EVENT_TYPE] = "start"
            doc[EVENT_ACTION] = "exec"
            doc[EVENT_OUTCOME] = "success"
            doc[PROCESS_NAME] = proc_name
            doc[PROCESS_PARENT_NAME] = parent_name
            doc[PROCESS_EXECUTABLE] = exe
            doc[PROCESS_COMMAND_LINE] = f"{exe} --normal"
            doc[PROCESS_PID] = rng.randint(1000, 32000)
        else:
            src_bytes = rng.randint(200, 15000)
            dst_bytes = rng.randint(400, 45000)
            doc[EVENT_TYPE] = "connection"
            doc[EVENT_ACTION] = "network_flow"
            doc[EVENT_OUTCOME] = "success"
            doc[SOURCE_IP] = host_ip
            doc[SOURCE_PORT] = rng.randint(32768, 60999)
            doc[DESTINATION_IP] = f"198.51.100.{rng.randint(1, 30)}"
            doc[DESTINATION_PORT] = rng.choice(STANDARD_PORTS)
            doc[NETWORK_PROTOCOL] = "tcp"
            doc[NETWORK_DIRECTION] = "outbound"
            doc[SOURCE_BYTES] = src_bytes
            doc[DESTINATION_BYTES] = dst_bytes
            doc[NETWORK_BYTES] = src_bytes + dst_bytes

        events.append(doc)

    # Inject planted anomalies for UEBA testing:
    # 1. After-hours login burst (02:00 UTC) with failed logins followed by success
    burst_start = datetime(2026, 11, 20, 2, 10, 0, tzinfo=UTC)
    for j in range(8):
        outcome = "failure" if j < 6 else "success"
        events.append(
            {
                TIMESTAMP: (burst_start + timedelta(seconds=j * 15)).isoformat(),
                EVENT_CATEGORY: "authentication",
                EVENT_TYPE: "start",
                EVENT_ACTION: "logon-failed" if outcome == "failure" else "logged-in",
                EVENT_OUTCOME: outcome,
                EVENT_DATASET: "sample.authentication",
                USER_NAME: "jdoe",
                USER_DOMAIN: "CORP",
                HOST_NAME: "srv-ad-01",
                HOST_IP: "10.10.2.10",
                SOURCE_IP: "203.0.113.77",
                SOURCE_PORT: 51200 + j,
            }
        )

    # 2. Rare suspicious process (office app -> powershell.exe)
    events.append(
        {
            TIMESTAMP: datetime(2026, 11, 20, 14, 33, 0, tzinfo=UTC).isoformat(),
            EVENT_CATEGORY: "process",
            EVENT_TYPE: "start",
            EVENT_ACTION: "exec",
            EVENT_OUTCOME: "success",
            EVENT_DATASET: "sample.process",
            USER_NAME: "asmith",
            USER_DOMAIN: "CORP",
            HOST_NAME: "wkstn-02",
            HOST_IP: "10.10.1.12",
            PROCESS_NAME: "powershell.exe",
            PROCESS_PARENT_NAME: "winword.exe",
            PROCESS_EXECUTABLE: "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
            PROCESS_COMMAND_LINE: "powershell.exe -NoProfile -EncodedCommand ZQBjAGgAbwA=",
            PROCESS_PID: 9942,
        }
    )

    # 3. Unusual destination port network connection
    events.append(
        {
            TIMESTAMP: datetime(2026, 11, 20, 15, 5, 0, tzinfo=UTC).isoformat(),
            EVENT_CATEGORY: "network",
            EVENT_TYPE: "connection",
            EVENT_ACTION: "network_flow",
            EVENT_OUTCOME: "success",
            EVENT_DATASET: "sample.network",
            USER_NAME: "mbrown",
            USER_DOMAIN: "CORP",
            HOST_NAME: "srv-db-01",
            HOST_IP: "10.10.2.30",
            SOURCE_IP: "10.10.2.30",
            SOURCE_PORT: 49812,
            DESTINATION_IP: "203.0.113.99",
            DESTINATION_PORT: 4444,
            NETWORK_PROTOCOL: "tcp",
            NETWORK_DIRECTION: "outbound",
            SOURCE_BYTES: 1250000,
            DESTINATION_BYTES: 8400,
            NETWORK_BYTES: 1258400,
        }
    )

    events.sort(key=lambda d: str(d[TIMESTAMP]))
    return events


def main() -> None:
    """CLI entrypoint to write synthetic ECS events to NDJSON."""
    parser = argparse.ArgumentParser(description="Generate synthetic ECS NDJSON sample data.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/sample_ecs.ndjson"),
        help="Output NDJSON path (default: data/sample_ecs.ndjson)",
    )
    parser.add_argument("--count", type=int, default=300, help="Base event count")
    parser.add_argument("--seed", type=int, default=42, help="RNG seed")
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    events = generate_events(seed=args.seed, count=args.count)
    with args.output.open("w", encoding="utf-8") as fh:
        for doc in events:
            fh.write(json.dumps(doc) + "\n")

    print(f"Wrote {len(events)} synthetic ECS events to {args.output}")


if __name__ == "__main__":
    main()
