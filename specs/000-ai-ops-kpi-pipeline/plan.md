# Implementation Plan: AI Ops KPI & Evidence Pipeline (Prototype)

**Branch**: `main` | **Date**: 2025-12-12 | **Spec**: `SPEC.md`

## Summary

Build a tiny pipeline that ingests KPI snapshots (JSON/CSV), appends them to a metrics log, runs simple aggregations over time windows, and records evidence of each ingest/aggregate run. Start with a CLI; optional HTTP layer only if time allows.

## Technical Context

- **Language/Version**: Python 3.11 (adjust if repo chooses Node)
- **Primary Dependencies**: `pandas` optional; prefer stdlib `csv`/`json` for simplicity; `click`/`typer` for CLI ergonomics
- **Storage**: Local files under `data/` — `metrics.csv` or `metrics.jsonl`; `evidence.jsonl`
- **Testing**: pytest (unit for loader, aggregator, evidence logging)
- **Target Platform**: Local macOS/Linux
- **Project Type**: Single CLI/service
- **Constraints**: Keep KPIs generic; no secrets; offline-friendly; minimal footprint

## Constitution Check

- Keep examples generic; no employer/product names.
- No secrets or external data sources baked into code.
- Prefer small, explicit modules: loader, appender, aggregator, reporter, evidence logger.

## Project Structure

```text
specs/000-ai-ops-kpi-pipeline/
├── plan.md
├── tasks.md
└── research.md        # optional notes if needed
src/
├── loader/            # snapshot loaders/parsers
├── log/               # metrics log append/read utilities
├── aggregate/         # aggregation functions
├── report/            # CSV/Markdown/JSON report writers
└── cli/               # CLI entry
 data/
├── metrics.csv|jsonl  # metrics log
└── evidence.jsonl     # evidence log
```

**Structure Decision**: Single-project CLI with file-based logs and simple aggregations; no DB or orchestration.

## Plan / Phases

- **Phase 0: Models & Config** — Define dataclasses/TypedDicts for snapshots, log entries, aggregates, evidence; set up config and logging helpers.
- **Phase 1: Loader & Log** — Implement snapshot loader (JSON + CSV), validation, and metrics log append/read utilities.
- **Phase 2: Aggregation** — Compute totals/means/error rates over a window; support date-range and "last N" entries.
- **Phase 3: Reporting** — Emit JSON and CSV summaries; optional Markdown narrative; small helper to format numbers.
- **Phase 4: Evidence Logging** — Append evidence JSONL per ingest/aggregate run (timestamp, operation, records_written, window, note).
- **Phase 5: CLI** — Commands: `ingest` (append snapshot) and `aggregate` (produce summary); flags for paths/formats/note.
- **Phase 6: Optional HTTP** — Thin endpoint wrapping ingest/aggregate if time allows.

## Risks / Open Questions

- Date parsing/validation: decide on strict ISO 8601; reject ambiguous timestamps.
- Metrics shape heterogeneity: allow flexible KPI keys but require numeric values; maybe provide allowlist in config.
- Dependency footprint: prefer stdlib; only add pandas if needed for convenience.

## Success Criteria

- CLI can append a snapshot to metrics log.
- CLI can aggregate a window and write CSV/JSON (and Markdown if enabled).
- Evidence log gains an entry per ingest/aggregate.
- README documents run steps with sample files.
