"""Tests for the aggregation module."""

from __future__ import annotations

import pytest

from src.aggregate.aggregator import (
    aggregate_rows,
    filter_by_window,
    filter_last_n,
)


@pytest.fixture
def sample_rows() -> list[dict]:
    return [
        {
            "system_id": "test-system",
            "period_start": "2025-01-10T00:00:00Z",
            "period_end": "2025-01-10T23:59:59Z",
            "requests_total": "100",
            "requests_success": "95",
            "requests_error": "5",
            "latency_p95_ms": "200",
            "cost_usd": "10.0",
        },
        {
            "system_id": "test-system",
            "period_start": "2025-01-11T00:00:00Z",
            "period_end": "2025-01-11T23:59:59Z",
            "requests_total": "200",
            "requests_success": "190",
            "requests_error": "10",
            "latency_p95_ms": "300",
            "cost_usd": "15.0",
        },
        {
            "system_id": "other-system",
            "period_start": "2025-01-10T00:00:00Z",
            "period_end": "2025-01-10T23:59:59Z",
            "requests_total": "50",
            "requests_success": "48",
            "requests_error": "2",
            "latency_p95_ms": "100",
            "cost_usd": "5.0",
        },
    ]


def test_filter_by_window(sample_rows: list[dict]) -> None:
    filtered = filter_by_window(sample_rows, "2025-01-10", "2025-01-10")
    assert len(filtered) == 2  # two systems on Jan 10


def test_filter_by_window_full_range(sample_rows: list[dict]) -> None:
    filtered = filter_by_window(sample_rows, "2025-01-10", "2025-01-11")
    assert len(filtered) == 3


def test_filter_last_n(sample_rows: list[dict]) -> None:
    filtered = filter_last_n(sample_rows, 2)
    assert len(filtered) == 2
    assert filtered[0]["period_start"] == "2025-01-11T00:00:00Z"


def test_aggregate_rows_all_systems(sample_rows: list[dict]) -> None:
    results = aggregate_rows(
        sample_rows,
        window_start="2025-01-10",
        window_end="2025-01-11",
    )
    assert len(results) == 2  # two distinct systems

    # Find test-system result
    ts_result = next(r for r in results if r.system_id == "test-system")
    assert ts_result.aggregates["requests_total"] == 300.0
    assert ts_result.aggregates["requests_error"] == 15.0
    assert ts_result.aggregates["error_rate"] == pytest.approx(0.05)
    assert ts_result.record_count == 2


def test_aggregate_rows_single_system(sample_rows: list[dict]) -> None:
    results = aggregate_rows(
        sample_rows,
        window_start="2025-01-10",
        window_end="2025-01-11",
        system_id="other-system",
    )
    assert len(results) == 1
    assert results[0].system_id == "other-system"
    assert results[0].aggregates["requests_total"] == 50.0


def test_aggregate_empty_rows() -> None:
    results = aggregate_rows([], window_start="2025-01-10", window_end="2025-01-11")
    assert results == []


def test_aggregate_computes_mean_for_latency(sample_rows: list[dict]) -> None:
    results = aggregate_rows(
        sample_rows,
        window_start="2025-01-10",
        window_end="2025-01-11",
    )
    ts_result = next(r for r in results if r.system_id == "test-system")
    # avg of 200 and 300
    assert ts_result.aggregates["avg_latency_p95_ms"] == 250.0
