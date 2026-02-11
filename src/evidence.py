"""Evidence logging: append structured entries for each pipeline operation."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from src.models import EvidenceEntry

DEFAULT_EVIDENCE_PATH = "data/evidence.jsonl"


def log_evidence(
    operation: str,
    records_written: int = 0,
    system_id: str = "*",
    window_start: str = "",
    window_end: str = "",
    note: str = "",
    evidence_path: str | Path = DEFAULT_EVIDENCE_PATH,
) -> EvidenceEntry:
    """Create and append an evidence entry to the evidence log.

    Returns the entry that was written.
    """
    evidence_path = Path(evidence_path)
    evidence_path.parent.mkdir(parents=True, exist_ok=True)

    entry = EvidenceEntry(
        timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        operation=operation,
        system_id=system_id,
        records_written=records_written,
        window_start=window_start,
        window_end=window_end,
        note=note,
    )

    with open(evidence_path, "a") as f:
        f.write(json.dumps(entry.to_dict()) + "\n")

    return entry
