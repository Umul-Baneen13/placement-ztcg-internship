#!/usr/bin/env python3
"""Generate deterministic, fictional authentication and API security events."""

from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

USERS = ["u-1001", "u-1002", "u-1003", "u-1004"]
IPS = ["192.0.2.10", "192.0.2.11", "198.51.100.20", "203.0.113.8"]
RESOURCES = ["invoice", "profile", "ticket"]


def generate(count: int, seed: int, start: datetime) -> list[dict[str, object]]:
    if count < 1:
        raise ValueError("count must be at least 1")
    rng = random.Random(seed)
    events = []
    for i in range(count):
        ts = (start + timedelta(seconds=i * 7)).isoformat().replace("+00:00", "Z")
        actor = rng.choice(USERS)
        ip = rng.choice(IPS)
        roll = rng.random()
        if roll < 0.70:
            event = {"event_type": "auth.login", "outcome": "success", "user_id": actor,
                     "source_ip": ip, "method": "password+mfa", "http_status": 200}
        elif roll < 0.88:
            event = {"event_type": "auth.login", "outcome": "failure", "user_id": actor,
                     "source_ip": ip, "reason": rng.choice(["invalid_password", "mfa_denied"]),
                     "http_status": 401}
        elif roll < 0.95:
            event = {"event_type": "api.request", "outcome": "success", "user_id": actor,
                     "source_ip": ip, "method": "GET", "path": "/api/v1/profile",
                     "http_status": 200, "latency_ms": rng.randint(18, 240)}
        else:
            # Fictional authorization probe: actor requests another user's object.
            target = rng.choice([u for u in USERS if u != actor])
            kind = rng.choice(RESOURCES)
            event = {"event_type": "api.authorization_probe", "outcome": "denied",
                     "user_id": actor, "source_ip": ip, "method": "GET",
                     "path": f"/api/v1/{kind}/{target}", "resource_owner_id": target,
                     "reason": "owner_mismatch", "http_status": 403}
        events.append({"timestamp": ts, "event_id": f"evt-{seed:04d}-{i + 1:06d}", **event})
    return events


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=100, help="number of events (default: 100)")
    parser.add_argument("--seed", type=int, default=2026, help="repeatable random seed")
    parser.add_argument("--output", type=Path, help="write JSONL to this path; stdout by default")
    parser.add_argument("--start", default="2026-01-01T00:00:00Z", help="UTC ISO-8601 start time")
    args = parser.parse_args()
    start = datetime.fromisoformat(args.start.replace("Z", "+00:00"))
    if start.tzinfo is None:
        parser.error("--start must include a timezone, for example Z")
    lines = "".join(json.dumps(row, sort_keys=True) + "\n" for row in generate(args.count, args.seed, start))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(lines, encoding="utf-8")
    else:
        print(lines, end="")


if __name__ == "__main__":
    main()
