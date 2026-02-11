"""Aggregation functions for KPI metrics over time windows."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from src.models import AggregateResult


def _parse_date(date_str: str) -> datetime:
    """Parse a date or datetime string to a datetime object.

    Supports ISO 8601 dates like '2025-01-10' and datetimes like
    '2025-01-10T00:00:00Z'.
    """
    date_str = date_str.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unable to parse date: {date_str}")


def filter_by_window(
    rows: list[dict[str, Any]],
    window_start: str,
    window_end: str,
) -> list[dict[str, Any]]:
    """Filter metrics rows to those whose period_start falls within the window."""
    ws = _parse_date(window_start)
    we = _parse_date(window_end)
    filtered: list[dict[str, Any]] = []
    for row in rows:
        ps = row.get("period_start", "")
        if not ps:
            continue
        try:
            row_date = _parse_date(ps)
        except ValueError:
            continue
        if ws <= row_date <= we:
            filtered.append(row)
    return filtered


def filter_last_n(
    rows: list[dict[str, Any]],
    n: int,
) -> list[dict[str, Any]]:
    """Return the last N rows from the metrics log."""
    return rows[-n:] if n > 0 else rows


def aggregate_rows(
    rows: list[dict[str, Any]],
    window_start: str,
    window_end: str,
    system_id: str | None = None,
) -> list[AggregateResult]:
    """Aggregate numeric KPI values across rows, grouped by system_id.

    For each system, computes:
    - totals for *_total, *_success, *_error columns
    - means for latency_* and cost_* columns
    - error_rate = total errors / total requests
    """
    if system_id:
        rows = [r for r in rows if r.get("system_id") == system_id]

    # Group by system_id
    groups: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        sid = row.get("system_id", "unknown")
        groups.setdefault(sid, []).append(row)

    results: list[AggregateResult] = []
    for sid, group_rows in groups.items():
        agg = _aggregate_group(group_rows)
        results.append(
            AggregateResult(
                system_id=sid,
                window_start=window_start,
                window_end=window_end,
                aggregates=agg,
                record_count=len(group_rows),
            )
        )
    return results


def _aggregate_group(rows: list[dict[str, Any]]) -> dict[str, float]:
    """Compute aggregated metrics for a group of rows."""
    # Collect all numeric KPI keys (exclude metadata columns)
    meta_keys = {"system_id", "period_start", "period_end"}
    kpi_keys: set[str] = set()
    for row in rows:
        for key in row:
            if key not in meta_keys:
                kpi_keys.add(key)

    # Classify keys for sum vs mean
    sum_suffixes = ("_total", "_success", "_error")
    mean_prefixes = ("latency_", "cost_")

    aggregates: dict[str, float] = {}
    for key in sorted(kpi_keys):
        values: list[float] = []
        for row in rows:
            val = row.get(key)
            if val is None or val == "":
                continue
            try:
                values.append(float(val))
            except (TypeError, ValueError):
                continue

        if not values:
            continue

        is_sum = any(key.endswith(s) for s in sum_suffixes)
        is_mean = any(key.startswith(p) for p in mean_prefixes)

        if is_sum:
            aggregates[key] = sum(values)
        elif is_mean:
            aggregates[f"avg_{key}"] = round(sum(values) / len(values), 4)
        else:
            # Default: compute both sum and mean, store mean
            aggregates[f"avg_{key}"] = round(sum(values) / len(values), 4)

    # Compute error rate if applicable
    total_requests = aggregates.get("requests_total", 0)
    total_errors = aggregates.get("requests_error", 0)
    if total_requests > 0:
        aggregates["error_rate"] = round(total_errors / total_requests, 4)

    return aggregates
