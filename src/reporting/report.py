"""Generate CSV/JSON threat reports."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

try:
    import pandas as pd
except ImportError:  # pragma: no cover - optional dependency fallback
    pd = None


REPORT_COLUMNS = [
    "source",
    "threat_type",
    "object",
    "severity",
    "score",
    "action",
    "details",
]


def write_reports(
    findings: list[Any],
    output_dir: Path,
    csv_name: str = "report.csv",
    json_name: str = "report.json",
) -> tuple[Path, Path]:
    """Write findings to CSV and JSON files under output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = [finding.to_record() for finding in findings]

    csv_path = output_dir / csv_name
    json_path = output_dir / json_name

    if pd is not None:
        dataframe = pd.DataFrame(rows, columns=REPORT_COLUMNS)
        dataframe.to_csv(csv_path, index=False)
    else:
        with csv_path.open("w", encoding="utf-8", newline="") as report_file:
            writer = csv.DictWriter(report_file, fieldnames=REPORT_COLUMNS)
            writer.writeheader()
            for row in rows:
                writer.writerow(_normalize_report_row(row))

    with json_path.open("w", encoding="utf-8") as report_file:
        json.dump([_normalize_report_row(row) for row in rows], report_file, indent=2)

    return csv_path, json_path


def _normalize_report_row(row: dict[str, Any]) -> dict[str, Any]:
    normalized = dict.fromkeys(REPORT_COLUMNS, "")
    normalized.update(row)
    return normalized

