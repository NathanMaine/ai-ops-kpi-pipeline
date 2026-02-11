"""Data models for the AI Ops KPI pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class KpiSnapshot:
    """A single KPI snapshot for a time period."""

    system_id: str
    period_start: str
    period_end: str
    kpis: dict[str, float]

    def flat_dict(self) -> dict[str, Any]:
        """Return a flat dictionary suitable for CSV row output."""
        row: dict[str, Any] = {
            "system_id": self.system_id,
            "period_start": self.period_start,
            "period_end": self.period_end,
        }
        row.update(self.kpis)
        return row


@dataclass
class AggregateResult:
    """Result of an aggregation over a time window."""

    system_id: str
    window_start: str
    window_end: str
    aggregates: dict[str, float]
    record_count: int = 0


@dataclass
class EvidenceEntry:
    """A single evidence log entry."""

    timestamp: str
    operation: str
    system_id: str = "*"
    records_written: int = 0
    window_start: str = ""
    window_end: str = ""
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "operation": self.operation,
            "system_id": self.system_id,
            "records_written": self.records_written,
            "window_start": self.window_start,
            "window_end": self.window_end,
            "note": self.note,
        }
