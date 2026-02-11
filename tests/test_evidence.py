"""Tests for the evidence logging module."""

import json
import pytest
from pathlib import Path

from src.evidence import log_evidence


def test_log_evidence_creates_file(tmp_path: Path) -> None:
    evidence_path = tmp_path / "evidence.jsonl"
    entry = log_evidence(
        operation="ingest_snapshot",
        records_written=1,
        system_id="test-system",
        evidence_path=evidence_path,
    )

    assert evidence_path.exists()
    assert entry.operation == "ingest_snapshot"
    assert entry.records_written == 1

    lines = evidence_path.read_text().strip().split("\n")
    assert len(lines) == 1

    data = json.loads(lines[0])
    assert data["operation"] == "ingest_snapshot"
    assert data["system_id"] == "test-system"


def test_log_evidence_appends(tmp_path: Path) -> None:
    evidence_path = tmp_path / "evidence.jsonl"

    log_evidence(operation="ingest_snapshot", records_written=1, evidence_path=evidence_path)
    log_evidence(operation="aggregate_window", records_written=3, evidence_path=evidence_path)

    lines = evidence_path.read_text().strip().split("\n")
    assert len(lines) == 2

    assert json.loads(lines[0])["operation"] == "ingest_snapshot"
    assert json.loads(lines[1])["operation"] == "aggregate_window"


def test_log_evidence_with_window(tmp_path: Path) -> None:
    evidence_path = tmp_path / "evidence.jsonl"
    entry = log_evidence(
        operation="aggregate_window",
        records_written=2,
        window_start="2025-01-01",
        window_end="2025-01-07",
        note="weekly summary",
        evidence_path=evidence_path,
    )

    data = json.loads(evidence_path.read_text().strip())
    assert data["window_start"] == "2025-01-01"
    assert data["window_end"] == "2025-01-07"
    assert data["note"] == "weekly summary"


def test_log_evidence_creates_parent_dirs(tmp_path: Path) -> None:
    evidence_path = tmp_path / "nested" / "dir" / "evidence.jsonl"
    log_evidence(operation="test_op", evidence_path=evidence_path)
    assert evidence_path.exists()
