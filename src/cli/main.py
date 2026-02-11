"""CLI entry point for the AI Ops KPI pipeline."""

from __future__ import annotations

import click

from src.aggregate.aggregator import aggregate_rows, filter_by_window, filter_last_n
from src.evidence import log_evidence
from src.loader.snapshot import load_snapshot_json
from src.log.metrics import (
    append_to_csv,
    append_to_jsonl,
    read_csv_log,
    read_jsonl_log,
)
from src.report.writer import (
    format_report_path,
    write_csv_report,
    write_json_report,
    write_markdown_report,
)


@click.group()
def cli() -> None:
    """AI Ops KPI & Evidence Pipeline CLI."""
    pass


@cli.command()
@click.option("--file", "file_path", required=True, help="Path to snapshot JSON file.")
@click.option(
    "--metrics-log",
    default="data/metrics.csv",
    show_default=True,
    help="Path to the metrics log file.",
)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["csv", "jsonl"]),
    default="csv",
    show_default=True,
    help="Metrics log format.",
)
@click.option(
    "--evidence-log",
    default="data/evidence.jsonl",
    show_default=True,
    help="Path to the evidence log.",
)
@click.option("--note", default="", help="Optional note for the evidence log entry.")
def ingest(
    file_path: str,
    metrics_log: str,
    fmt: str,
    evidence_log: str,
    note: str,
) -> None:
    """Ingest a KPI snapshot and append it to the metrics log."""
    snapshot = load_snapshot_json(file_path)

    if fmt == "csv":
        append_to_csv(snapshot, metrics_log)
    else:
        append_to_jsonl(snapshot, metrics_log)

    entry = log_evidence(
        operation="ingest_snapshot",
        records_written=1,
        system_id=snapshot.system_id,
        note=note,
        evidence_path=evidence_log,
    )

    click.echo(
        f"Ingested snapshot for '{snapshot.system_id}' -> {metrics_log} "
        f"(evidence: {evidence_log})"
    )


@cli.command()
@click.option(
    "--metrics-log",
    default="data/metrics.csv",
    show_default=True,
    help="Path to the metrics log file.",
)
@click.option(
    "--log-format",
    type=click.Choice(["csv", "jsonl"]),
    default="csv",
    show_default=True,
    help="Metrics log format to read.",
)
@click.option("--window-start", default=None, help="Start of aggregation window (YYYY-MM-DD).")
@click.option("--window-end", default=None, help="End of aggregation window (YYYY-MM-DD).")
@click.option("--last-n", default=0, type=int, help="Use last N entries instead of date window.")
@click.option("--system-id", default=None, help="Filter to a specific system.")
@click.option("--out", "out_path", required=True, help="Output file path for the report.")
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["csv", "json", "markdown"]),
    default="csv",
    show_default=True,
    help="Output report format.",
)
@click.option(
    "--evidence-log",
    default="data/evidence.jsonl",
    show_default=True,
    help="Path to the evidence log.",
)
@click.option("--note", default="", help="Optional note for the evidence log entry.")
def aggregate(
    metrics_log: str,
    log_format: str,
    window_start: str | None,
    window_end: str | None,
    last_n: int,
    system_id: str | None,
    out_path: str,
    fmt: str,
    evidence_log: str,
    note: str,
) -> None:
    """Aggregate metrics over a time window and produce a report."""
    # Read the metrics log
    if log_format == "csv":
        rows = read_csv_log(metrics_log)
    else:
        rows = read_jsonl_log(metrics_log)

    if not rows:
        click.echo("No data found in metrics log.")
        return

    # Filter rows
    if last_n > 0:
        rows = filter_last_n(rows, last_n)
        # Derive window from filtered rows
        if not window_start:
            window_start = rows[0].get("period_start", "")
        if not window_end:
            window_end = rows[-1].get("period_end", "")
    elif window_start and window_end:
        rows = filter_by_window(rows, window_start, window_end)
    else:
        click.echo("Provide --window-start/--window-end or --last-n.")
        return

    if not rows:
        click.echo("No data in the specified window.")
        return

    # Ensure window strings are set
    window_start = window_start or ""
    window_end = window_end or ""

    # Aggregate
    results = aggregate_rows(rows, window_start, window_end, system_id=system_id)

    # Write report
    report_path = format_report_path(out_path, fmt)
    if fmt == "csv":
        write_csv_report(results, report_path)
    elif fmt == "json":
        write_json_report(results, report_path)
    elif fmt == "markdown":
        write_markdown_report(results, report_path)

    total_records = sum(r.record_count for r in results)

    # Evidence
    entry = log_evidence(
        operation="aggregate_window",
        records_written=len(results),
        system_id=system_id or "*",
        window_start=window_start,
        window_end=window_end,
        note=note,
        evidence_path=evidence_log,
    )

    click.echo(
        f"Aggregated {total_records} record(s) for {len(results)} system(s) -> {report_path} "
        f"(evidence: {evidence_log})"
    )


if __name__ == "__main__":
    cli()
