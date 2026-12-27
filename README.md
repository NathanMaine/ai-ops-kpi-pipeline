# AI Ops KPI & Evidence Pipeline (Prototype)

This repository contains a small, personal proof-of-concept for an **AI Ops KPI & Evidence Pipeline**.

The goal is to experiment with a lightweight pipeline that can:

- Accept small **KPI and event snapshots** for AI/automation projects
- Append them to a **durable metrics/evidence log**
- Generate compact **aggregated views** (e.g., weekly summaries)
- Produce simple **report artifacts** (CSV/Markdown/JSON)
- Track that these captures occurred via a minimal **evidence record**

This is a personal R&D prototype, not a production analytics or governance platform.

<!-- current-status:start -->
## Current status

Last update applied: 2026-12-27.

**Changed in this update**

- Updated `.gitignore`.

**Checked**

- On macOS: 35 tests pass.
- `python -m src.cli.main ingest --file data/sample_snapshot.json --metrics-log data/metrics.csv` runs without errors.
<!-- current-status:end -->

## Quick Start

### Prerequisites

- Python 3.8+
- `click` library

### Install Dependencies

```bash
pip install click
# For development/testing:
pip install pytest
```

### Ingest a KPI Snapshot

Append a JSON snapshot to the metrics log:

```bash
python -m src.cli.main ingest \
  --file data/sample_snapshot.json \
  --metrics-log data/metrics.csv
```

Options:

- `--format csv|jsonl` -- metrics log format (default: csv)
- `--evidence-log <path>` -- evidence log path (default: data/evidence.jsonl)
- `--note <text>` -- optional note for the evidence entry

### Aggregate Metrics

Generate an aggregated report over a time window:

```bash
python -m src.cli.main aggregate \
  --metrics-log data/metrics.csv \
  --window-start 2025-01-10 \
  --window-end 2025-01-11 \
  --out data/weekly-summary.csv \
  --format csv
```

Or use `--last-n` to aggregate the most recent N entries:

```bash
python -m src.cli.main aggregate \
  --metrics-log data/metrics.csv \
  --last-n 7 \
  --out data/report.json \
  --format json
```

Output formats: `csv`, `json`, `markdown`

Options:

- `--system-id <id>` -- filter to a specific system
- `--log-format csv|jsonl` -- metrics log format to read (default: csv)
- `--evidence-log <path>` -- evidence log path (default: data/evidence.jsonl)
- `--note <text>` -- optional note for the evidence entry

### Example End-to-End

```bash
# Ingest multiple snapshots
python -m src.cli.main ingest --file data/sample_snapshot.json --metrics-log data/metrics.csv
python -m src.cli.main ingest --file data/sample_snapshot_2.json --metrics-log data/metrics.csv
python -m src.cli.main ingest --file data/sample_snapshot_other.json --metrics-log data/metrics.csv

# Aggregate all systems for a date range
python -m src.cli.main aggregate \
  --metrics-log data/metrics.csv \
  --window-start 2025-01-10 \
  --window-end 2025-01-11 \
  --out data/weekly-summary.json \
  --format json

# Generate a Markdown report
python -m src.cli.main aggregate \
  --metrics-log data/metrics.csv \
  --last-n 3 \
  --out data/summary.md \
  --format markdown

# Check the evidence log
cat data/evidence.jsonl
```

## Running Tests

```bash
python -m pytest tests/ -v
```

## Project Structure

```text
src/
  models.py          - Data models (KpiSnapshot, AggregateResult, EvidenceEntry)
  evidence.py        - Evidence log append utility
  loader/
    snapshot.py      - JSON and CSV snapshot loaders with validation
  log/
    metrics.py       - Metrics log append/read (CSV and JSONL)
  aggregate/
    aggregator.py    - Aggregation functions (window filter, totals, means, error rates)
  report/
    writer.py        - Report writers (CSV, JSON, Markdown)
  cli/
    main.py          - CLI entry point (click)
data/
  sample_snapshot.json      - Example KPI snapshot
  sample_snapshot_2.json    - Second example snapshot
  sample_snapshot_other.json - Snapshot for a different system
tests/
  test_loader.py      - Snapshot loader tests
  test_metrics_log.py - Metrics log tests
  test_aggregator.py  - Aggregation tests
  test_report.py      - Report writer tests
  test_evidence.py    - Evidence logging tests
  test_cli.py         - CLI integration tests
```

## Status

- [X] Initial specification (`SPEC.md`)
- [X] Minimal flow: ingest snapshot -> append to log
- [X] Aggregation script(s) for basic KPIs
- [X] Evidence log for pipeline runs
- [X] Basic CLI entry points
- [X] Run instructions in README

## Non-goals

- Full-blown observability, BI, or data warehousing
- Real-time streaming pipelines
- Complex role-based access or multi-tenant reporting

## How this repo is structured

- `SPEC.md` -- detailed specification for this prototype
- `DISCLAIMER.md` -- IP and usage disclaimer
- `memory/constitution.md` -- constraints/instructions for IDE agents
- `specs/` -- implementation plan and task tracking
- `src/` -- implementation source code
- `data/` -- sample data and output logs
- `tests/` -- pytest test suite

---

See `SPEC.md` for detailed requirements.
