"""Tests for the report writer module."""

from __future__ import annotations

import csv
import json
import pytest
from pathlib import Path

from src.models import AggregateResult
from src.report.writer import (
    write_csv_report,
    write_json_report,
    write_markdown_report,
    format_report_path,
)


@pytest.fixture
def sample_results() -> list[AggregateResult]:
    return [
        AggregateResult(
            system_id="test-system",
            window_start="2025-01-10",
            window_end="2025-01-11",
            aggregates={
                "requests_total": 300.0,
                "requests_error": 15.0,
                "error_rate": 0.05,
                "avg_latency_p95_ms": 250.0,
            },
            record_count=2,
        ),
    ]


def test_write_json_report(tmp_path: Path, sample_results: list[AggregateResult]) -> None:
    out = tmp_path / "report.json"
    write_json_report(sample_results, out)

    data = json.loads(out.read_text())
    assert len(data) == 1
    assert data[0]["system_id"] == "test-system"
    assert data[0]["aggregates"]["requests_total"] == 300.0


def test_write_csv_report(tmp_path: Path, sample_results: list[AggregateResult]) -> None:
    out = tmp_path / "report.csv"
    write_csv_report(sample_results, out)

    with open(out) as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["system_id"] == "test-system"
    assert rows[0]["requests_total"] == "300.0"


def test_write_markdown_report(tmp_path: Path, sample_results: list[AggregateResult]) -> None:
    out = tmp_path / "report.md"
    write_markdown_report(sample_results, out)

    content = out.read_text()
    assert "# KPI Aggregation Summary" in content
    assert "test-system" in content
    assert "requests_total" in content


def test_write_csv_empty(tmp_path: Path) -> None:
    out = tmp_path / "empty.csv"
    write_csv_report([], out)
    assert not out.exists()  # no file written for empty results


def test_format_report_path() -> None:
    assert format_report_path("report.csv", "csv") == Path("report.csv")
    assert format_report_path("report", "json") == Path("report.json")
    assert format_report_path("report.csv", "json") == Path("report.json")
    assert format_report_path("output", "markdown") == Path("output.md")
