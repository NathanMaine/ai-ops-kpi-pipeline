"""Report writers: CSV, JSON, and Markdown output for aggregated results."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from src.models import AggregateResult


def write_json_report(results: list[AggregateResult], out_path: str | Path) -> None:
    """Write aggregation results as a JSON file."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    data = []
    for r in results:
        data.append({
            "system_id": r.system_id,
            "window_start": r.window_start,
            "window_end": r.window_end,
            "record_count": r.record_count,
            "aggregates": r.aggregates,
        })

    with open(out_path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def write_csv_report(results: list[AggregateResult], out_path: str | Path) -> None:
    """Write aggregation results as a flat CSV file."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if not results:
        return

    # Build fieldnames from all results
    fieldnames = ["system_id", "window_start", "window_end", "record_count"]
    agg_keys: set[str] = set()
    for r in results:
        agg_keys.update(r.aggregates.keys())
    fieldnames.extend(sorted(agg_keys))

    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            row: dict[str, Any] = {
                "system_id": r.system_id,
                "window_start": r.window_start,
                "window_end": r.window_end,
                "record_count": r.record_count,
            }
            row.update(r.aggregates)
            writer.writerow(row)


def write_markdown_report(results: list[AggregateResult], out_path: str | Path) -> None:
    """Write aggregation results as a Markdown summary."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    lines.append("# KPI Aggregation Summary\n")

    for r in results:
        lines.append(f"## System: {r.system_id}\n")
        lines.append(f"- **Window**: {r.window_start} to {r.window_end}")
        lines.append(f"- **Records**: {r.record_count}\n")
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        for key, val in sorted(r.aggregates.items()):
            if "rate" in key:
                lines.append(f"| {key} | {val:.2%} |")
            else:
                lines.append(f"| {key} | {val:,.2f} |")
        lines.append("")

    with open(out_path, "w") as f:
        f.write("\n".join(lines) + "\n")


def format_report_path(base_path: str | Path, fmt: str) -> Path:
    """Return the output path with the correct extension for the format."""
    base = Path(base_path)
    ext_map = {"csv": ".csv", "json": ".json", "markdown": ".md", "md": ".md"}
    ext = ext_map.get(fmt, f".{fmt}")
    if base.suffix == ext:
        return base
    return base.with_suffix(ext)
