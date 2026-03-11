"""Load and parse Suricata eve-like logs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_suricata_events(log_path: Path) -> list[dict[str, Any]]:
    """Load newline-delimited JSON events from a Suricata log file."""
    events: list[dict[str, Any]] = []

    if not log_path.exists():
        print(f"[WARN] Suricata log file not found: {log_path}")
        return events

    with log_path.open("r", encoding="utf-8") as log_file:
        for line_number, raw_line in enumerate(log_file, start=1):
            line = raw_line.strip()
            if not line:
                continue

            try:
                parsed = json.loads(line)
            except json.JSONDecodeError:
                print(
                    "[WARN] Skipping malformed Suricata record "
                    f"(line {line_number} in {log_path.name})"
                )
                continue

            if isinstance(parsed, dict):
                events.append(parsed)

    return events

