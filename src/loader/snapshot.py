"""Snapshot loader: parse JSON (and CSV) KPI snapshot files."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from src.models import KpiSnapshot

REQUIRED_FIELDS = {"system_id", "period_start", "period_end", "kpis"}


def load_snapshot_json(path: str | Path) -> KpiSnapshot:
    """Load a KPI snapshot from a JSON file.

    The JSON must contain: system_id, period_start, period_end, kpis (object
    with numeric values).
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Snapshot file not found: {path}")

    with open(path, "r") as f:
        data: dict[str, Any] = json.load(f)

    return parse_snapshot_dict(data)


def parse_snapshot_dict(data: dict[str, Any]) -> KpiSnapshot:
    """Parse and validate a snapshot dictionary."""
    missing = REQUIRED_FIELDS - set(data.keys())
    if missing:
        raise ValueError(f"Snapshot missing required fields: {missing}")

    kpis = data["kpis"]
    if not isinstance(kpis, dict):
        raise ValueError("'kpis' must be a JSON object with numeric values")

    # Coerce all KPI values to float
    numeric_kpis: dict[str, float] = {}
    for key, val in kpis.items():
        try:
            numeric_kpis[key] = float(val)
        except (TypeError, ValueError):
            raise ValueError(f"KPI '{key}' has non-numeric value: {val}")

    return KpiSnapshot(
        system_id=str(data["system_id"]),
        period_start=str(data["period_start"]),
        period_end=str(data["period_end"]),
        kpis=numeric_kpis,
    )


def load_snapshot_csv(path: str | Path) -> list[KpiSnapshot]:
    """Load one or more KPI snapshots from a CSV file.

    Expects columns: system_id, period_start, period_end, plus any number of
    KPI columns (numeric).
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Snapshot file not found: {path}")

    snapshots: list[KpiSnapshot] = []
    with open(path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            kpis: dict[str, float] = {}
            for key, val in row.items():
                if key in ("system_id", "period_start", "period_end"):
                    continue
                try:
                    kpis[key] = float(val)
                except (TypeError, ValueError):
                    continue  # skip non-numeric columns
            snapshots.append(
                KpiSnapshot(
                    system_id=row["system_id"],
                    period_start=row["period_start"],
                    period_end=row["period_end"],
                    kpis=kpis,
                )
            )
    return snapshots
