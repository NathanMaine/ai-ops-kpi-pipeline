# Tasks: AI Ops KPI & Evidence Pipeline (Prototype)

**Input**: SPEC.md + plan.md (000-ai-ops-kpi-pipeline)  
**Prereqs**: Data models defined; file-based logs in `data/`.

## Phase 1: Setup

- [ ] T001 Create project layout (`src/loader`, `src/log`, `src/aggregate`, `src/report`, `src/cli`, `tests/unit`, `data/`).
- [ ] T002 Add sample snapshot fixtures (JSON and CSV) and sample metrics/evidence logs in `data/`.
- [ ] T003 Configure logging utility and shared types/models.

## Phase 2: Loader and Log

- [ ] T010 Implement snapshot loader (JSON + CSV) with validation and clear errors.
- [ ] T011 Implement metrics log append/read (CSV or JSONL selectable via flag/config).
- [ ] T012 Normalize KPI values to numeric; handle missing/extra fields gracefully.

## Phase 3: Aggregation

- [ ] T020 Implement aggregation over date window or last-N entries (totals, means, error rate).
- [ ] T021 Support per-system and all-systems rollups.
- [ ] T022 Add basic trend helpers (delta vs prior window if available).

## Phase 4: Reporting

- [ ] T030 Write aggregated outputs to CSV and JSON; optional Markdown summary.
- [ ] T031 Include simple formatting (rounded metrics, percentages) and metadata (window, record counts).

## Phase 5: Evidence Logging

- [ ] T040 Append evidence entry per ingest/aggregate (timestamp, operation, records_written, window, note/config name).
- [ ] T041 Ensure evidence log path configurable; create parent dirs if missing.

## Phase 6: CLI

- [ ] T050 CLI `ingest --file <path> --metrics-log <path> [--format csv|jsonl] [--note <text>]`.
- [ ] T051 CLI `aggregate --metrics-log <path> --window-start <date> --window-end <date> [--last-n <N>] --out <path> [--format csv|json] [--note <text>]`.
- [ ] T052 Wire CLI to evidence logging; print concise summary to stdout.

## Optional (time permitting)

- [ ] T060 Thin HTTP endpoint wrapping ingest and aggregate.
- [ ] T061 Lightweight natural-language Markdown summary using an LLM (optional flag, no secrets embedded).
