"""Tests for the CLI commands."""

import json
import pytest
from pathlib import Path
from click.testing import CliRunner

from src.cli.main import cli


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def snapshot_file(tmp_path: Path) -> Path:
    data = {
        "system_id": "test-system",
        "period_start": "2025-01-10T00:00:00Z",
        "period_end": "2025-01-10T23:59:59Z",
        "kpis": {
            "requests_total": 100,
            "requests_success": 95,
            "requests_error": 5,
            "latency_p95_ms": 200,
            "cost_usd": 10.0,
        },
    }
    p = tmp_path / "snapshot.json"
    p.write_text(json.dumps(data))
    return p


@pytest.fixture
def snapshot_file_2(tmp_path: Path) -> Path:
    data = {
        "system_id": "test-system",
        "period_start": "2025-01-11T00:00:00Z",
        "period_end": "2025-01-11T23:59:59Z",
        "kpis": {
            "requests_total": 200,
            "requests_success": 190,
            "requests_error": 10,
            "latency_p95_ms": 300,
            "cost_usd": 15.0,
        },
    }
    p = tmp_path / "snapshot2.json"
    p.write_text(json.dumps(data))
    return p


def test_ingest_command(runner: CliRunner, snapshot_file: Path, tmp_path: Path) -> None:
    metrics_log = str(tmp_path / "metrics.csv")
    evidence_log = str(tmp_path / "evidence.jsonl")

    result = runner.invoke(cli, [
        "ingest",
        "--file", str(snapshot_file),
        "--metrics-log", metrics_log,
        "--evidence-log", evidence_log,
        "--note", "test ingest",
    ])

    assert result.exit_code == 0
    assert "Ingested snapshot" in result.output
    assert Path(metrics_log).exists()
    assert Path(evidence_log).exists()


def test_ingest_jsonl_format(runner: CliRunner, snapshot_file: Path, tmp_path: Path) -> None:
    metrics_log = str(tmp_path / "metrics.jsonl")
    evidence_log = str(tmp_path / "evidence.jsonl")

    result = runner.invoke(cli, [
        "ingest",
        "--file", str(snapshot_file),
        "--metrics-log", metrics_log,
        "--format", "jsonl",
        "--evidence-log", evidence_log,
    ])

    assert result.exit_code == 0
    lines = Path(metrics_log).read_text().strip().split("\n")
    assert len(lines) == 1
    data = json.loads(lines[0])
    assert data["system_id"] == "test-system"


def test_aggregate_command(
    runner: CliRunner,
    snapshot_file: Path,
    snapshot_file_2: Path,
    tmp_path: Path,
) -> None:
    metrics_log = str(tmp_path / "metrics.csv")
    evidence_log = str(tmp_path / "evidence.jsonl")
    out_path = str(tmp_path / "report.csv")

    # Ingest two snapshots
    runner.invoke(cli, [
        "ingest", "--file", str(snapshot_file),
        "--metrics-log", metrics_log, "--evidence-log", evidence_log,
    ])
    runner.invoke(cli, [
        "ingest", "--file", str(snapshot_file_2),
        "--metrics-log", metrics_log, "--evidence-log", evidence_log,
    ])

    # Aggregate
    result = runner.invoke(cli, [
        "aggregate",
        "--metrics-log", metrics_log,
        "--window-start", "2025-01-10",
        "--window-end", "2025-01-11",
        "--out", out_path,
        "--format", "csv",
        "--evidence-log", evidence_log,
    ])

    assert result.exit_code == 0
    assert "Aggregated" in result.output
    assert Path(out_path).exists()


def test_aggregate_json_format(
    runner: CliRunner,
    snapshot_file: Path,
    snapshot_file_2: Path,
    tmp_path: Path,
) -> None:
    metrics_log = str(tmp_path / "metrics.csv")
    evidence_log = str(tmp_path / "evidence.jsonl")
    out_path = str(tmp_path / "report.json")

    runner.invoke(cli, [
        "ingest", "--file", str(snapshot_file),
        "--metrics-log", metrics_log, "--evidence-log", evidence_log,
    ])
    runner.invoke(cli, [
        "ingest", "--file", str(snapshot_file_2),
        "--metrics-log", metrics_log, "--evidence-log", evidence_log,
    ])

    result = runner.invoke(cli, [
        "aggregate",
        "--metrics-log", metrics_log,
        "--window-start", "2025-01-10",
        "--window-end", "2025-01-11",
        "--out", out_path,
        "--format", "json",
        "--evidence-log", evidence_log,
    ])

    assert result.exit_code == 0
    data = json.loads(Path(out_path).read_text())
    assert len(data) == 1
    assert data[0]["system_id"] == "test-system"
    assert data[0]["aggregates"]["requests_total"] == 300.0


def test_aggregate_last_n(
    runner: CliRunner,
    snapshot_file: Path,
    snapshot_file_2: Path,
    tmp_path: Path,
) -> None:
    metrics_log = str(tmp_path / "metrics.csv")
    evidence_log = str(tmp_path / "evidence.jsonl")
    out_path = str(tmp_path / "report.json")

    runner.invoke(cli, [
        "ingest", "--file", str(snapshot_file),
        "--metrics-log", metrics_log, "--evidence-log", evidence_log,
    ])
    runner.invoke(cli, [
        "ingest", "--file", str(snapshot_file_2),
        "--metrics-log", metrics_log, "--evidence-log", evidence_log,
    ])

    result = runner.invoke(cli, [
        "aggregate",
        "--metrics-log", metrics_log,
        "--last-n", "1",
        "--out", out_path,
        "--format", "json",
        "--evidence-log", evidence_log,
    ])

    assert result.exit_code == 0
    data = json.loads(Path(out_path).read_text())
    assert len(data) == 1
    assert data[0]["aggregates"]["requests_total"] == 200.0


def test_aggregate_no_data(runner: CliRunner, tmp_path: Path) -> None:
    metrics_log = str(tmp_path / "empty.csv")
    evidence_log = str(tmp_path / "evidence.jsonl")
    out_path = str(tmp_path / "report.csv")

    result = runner.invoke(cli, [
        "aggregate",
        "--metrics-log", metrics_log,
        "--window-start", "2025-01-01",
        "--window-end", "2025-01-07",
        "--out", out_path,
        "--evidence-log", evidence_log,
    ])

    assert result.exit_code == 0
    assert "No data" in result.output


def test_aggregate_markdown_format(
    runner: CliRunner,
    snapshot_file: Path,
    tmp_path: Path,
) -> None:
    metrics_log = str(tmp_path / "metrics.csv")
    evidence_log = str(tmp_path / "evidence.jsonl")
    out_path = str(tmp_path / "report.md")

    runner.invoke(cli, [
        "ingest", "--file", str(snapshot_file),
        "--metrics-log", metrics_log, "--evidence-log", evidence_log,
    ])

    result = runner.invoke(cli, [
        "aggregate",
        "--metrics-log", metrics_log,
        "--last-n", "1",
        "--out", out_path,
        "--format", "markdown",
        "--evidence-log", evidence_log,
    ])

    assert result.exit_code == 0
    content = Path(out_path).read_text()
    assert "# KPI Aggregation Summary" in content
