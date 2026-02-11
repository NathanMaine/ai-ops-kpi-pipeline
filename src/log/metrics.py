"""Metrics log: append and read operations for the CSV/JSONL metrics log."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from src.models import KpiSnapshot


def append_to_csv(snapshot: KpiSnapshot, log_path: str | Path) -> None:
    """Append a single KPI snapshot as a row in a CSV metrics log.

    If the file does not exist, creates it with a header row.
    """
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    row = snapshot.flat_dict()
    file_exists = log_path.exists() and log_path.stat().st_size > 0

    if file_exists:
        # Read existing header to ensure column alignment
        with open(log_path, "r", newline="") as f:
            reader = csv.reader(f)
            existing_header = next(reader, None) or []
        # Merge any new KPI columns
        all_cols = list(existing_header)
        for col in row.keys():
            if col not in all_cols:
                all_cols.append(col)
        # If columns changed, rewrite the file
        if all_cols != existing_header:
            _rewrite_csv_with_new_columns(log_path, existing_header, all_cols)
        fieldnames = all_cols
    else:
        fieldnames = list(row.keys())

    with open(log_path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def append_to_jsonl(snapshot: KpiSnapshot, log_path: str | Path) -> None:
    """Append a single KPI snapshot as a JSON line in a JSONL metrics log."""
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    row = snapshot.flat_dict()
    with open(log_path, "a") as f:
        f.write(json.dumps(row) + "\n")


def read_csv_log(log_path: str | Path) -> list[dict[str, Any]]:
    """Read all rows from a CSV metrics log."""
    log_path = Path(log_path)
    if not log_path.exists():
        return []
    with open(log_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_jsonl_log(log_path: str | Path) -> list[dict[str, Any]]:
    """Read all rows from a JSONL metrics log."""
    log_path = Path(log_path)
    if not log_path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with open(log_path, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _rewrite_csv_with_new_columns(
    log_path: Path,
    old_header: list[str],
    new_header: list[str],
) -> None:
    """Rewrite a CSV file with an expanded set of columns."""
    rows: list[dict[str, str]] = []
    with open(log_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    with open(log_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=new_header, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
