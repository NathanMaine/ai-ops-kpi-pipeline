"""Tests for the snapshot loader module."""

import json
import pytest
from pathlib import Path

from src.loader.snapshot import load_snapshot_json, parse_snapshot_dict


@pytest.fixture
def sample_snapshot_path(tmp_path: Path) -> Path:
    data = {
        "system_id": "test-system",
        "period_start": "2025-01-10T00:00:00Z",
        "period_end": "2025-01-10T23:59:59Z",
        "kpis": {
            "requests_total": 100,
            "requests_success": 95,
            "requests_error": 5,
            "latency_p95_ms": 200,
        },
    }
    p = tmp_path / "snapshot.json"
    p.write_text(json.dumps(data))
    return p


def test_load_snapshot_json(sample_snapshot_path: Path) -> None:
    snapshot = load_snapshot_json(sample_snapshot_path)
    assert snapshot.system_id == "test-system"
    assert snapshot.period_start == "2025-01-10T00:00:00Z"
    assert snapshot.kpis["requests_total"] == 100.0
    assert snapshot.kpis["requests_error"] == 5.0


def test_load_snapshot_json_file_not_found() -> None:
    with pytest.raises(FileNotFoundError):
        load_snapshot_json("/nonexistent/path.json")


def test_parse_snapshot_dict_missing_fields() -> None:
    with pytest.raises(ValueError, match="missing required fields"):
        parse_snapshot_dict({"system_id": "x"})


def test_parse_snapshot_dict_non_numeric_kpi() -> None:
    with pytest.raises(ValueError, match="non-numeric"):
        parse_snapshot_dict({
            "system_id": "x",
            "period_start": "2025-01-10",
            "period_end": "2025-01-10",
            "kpis": {"bad_metric": "not_a_number"},
        })


def test_parse_snapshot_dict_kpis_not_dict() -> None:
    with pytest.raises(ValueError, match="must be a JSON object"):
        parse_snapshot_dict({
            "system_id": "x",
            "period_start": "2025-01-10",
            "period_end": "2025-01-10",
            "kpis": "invalid",
        })


def test_flat_dict(sample_snapshot_path: Path) -> None:
    snapshot = load_snapshot_json(sample_snapshot_path)
    flat = snapshot.flat_dict()
    assert flat["system_id"] == "test-system"
    assert flat["requests_total"] == 100.0
    assert "kpis" not in flat
