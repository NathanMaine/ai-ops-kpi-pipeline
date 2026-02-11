"""Tests for the metrics log append/read module."""

import json
import pytest
from pathlib import Path

from src.models import KpiSnapshot
from src.log.metrics import append_to_csv, append_to_jsonl, read_csv_log, read_jsonl_log


@pytest.fixture
def snapshot() -> KpiSnapshot:
    return KpiSnapshot(
        system_id="test-system",
        period_start="2025-01-10T00:00:00Z",
        period_end="2025-01-10T23:59:59Z",
        kpis={
            "requests_total": 100,
            "requests_success": 95,
            "requests_error": 5,
        },
    )


def test_append_and_read_csv(tmp_path: Path, snapshot: KpiSnapshot) -> None:
    log_path = tmp_path / "metrics.csv"

    append_to_csv(snapshot, log_path)
    rows = read_csv_log(log_path)

    assert len(rows) == 1
    assert rows[0]["system_id"] == "test-system"
    assert rows[0]["requests_total"] == "100"


def test_append_multiple_csv(tmp_path: Path, snapshot: KpiSnapshot) -> None:
    log_path = tmp_path / "metrics.csv"

    append_to_csv(snapshot, log_path)

    snapshot2 = KpiSnapshot(
        system_id="other-system",
        period_start="2025-01-11T00:00:00Z",
        period_end="2025-01-11T23:59:59Z",
        kpis={"requests_total": 200, "requests_success": 190, "requests_error": 10},
    )
    append_to_csv(snapshot2, log_path)

    rows = read_csv_log(log_path)
    assert len(rows) == 2
    assert rows[1]["system_id"] == "other-system"


def test_append_and_read_jsonl(tmp_path: Path, snapshot: KpiSnapshot) -> None:
    log_path = tmp_path / "metrics.jsonl"

    append_to_jsonl(snapshot, log_path)
    rows = read_jsonl_log(log_path)

    assert len(rows) == 1
    assert rows[0]["system_id"] == "test-system"
    assert rows[0]["requests_total"] == 100


def test_read_csv_nonexistent(tmp_path: Path) -> None:
    rows = read_csv_log(tmp_path / "does_not_exist.csv")
    assert rows == []


def test_read_jsonl_nonexistent(tmp_path: Path) -> None:
    rows = read_jsonl_log(tmp_path / "does_not_exist.jsonl")
    assert rows == []


def test_csv_creates_parent_dirs(tmp_path: Path, snapshot: KpiSnapshot) -> None:
    log_path = tmp_path / "nested" / "dir" / "metrics.csv"
    append_to_csv(snapshot, log_path)
    assert log_path.exists()
    rows = read_csv_log(log_path)
    assert len(rows) == 1
