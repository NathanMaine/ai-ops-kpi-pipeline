Constitution for IDE / AI Assistants (AI Ops KPI & Evidence Pipeline)
This document describes how IDE-integrated AI assistants (e.g., Copilot Chat) should behave when working in this repository.

1. General Rules
Treat this repository as a personal prototype, not a production analytics or governance system.

Avoid generating or suggesting:

- Employer-specific metric names, dashboards, or data sources
- Real datasets or internal schema definitions
- Any references to confidential systems or logs

Use generic KPI names and examples (e.g., requests_total, error_rate, latency_p95_ms).

2. Scope of Assistance
AI assistants may help with:

Implementing:

- CLI scripts or small services for ingest and aggregation
- Snapshot loaders (JSON/CSV)
- Metrics log appenders
- Aggregation functions
- Evidence logging (JSONL/CSV)

Designing:

- Data models for snapshots, metrics log entries, aggregates, and evidence entries
- Simple folder structures under data/ for logs and outputs

Writing:

- Tests/fixtures for sample snapshots and aggregation windows
- Documentation and usage examples.

AI assistants should not:

- Introduce heavy data frameworks (e.g., full-blown warehouses or orchestration) without clear benefit
- Embed secrets or connect to real external systems
- Recreate internal pipelines or data schemas from real organizations.

3. Design Preferences
Clear models, for example:

- KpiSnapshot
- MetricsLogEntry
- AggregateResult
- EvidenceEntry

Small, focused modules such as:

- snapshotLoader
- metricsAppender
- aggregator
- reportWriter
- evidenceLog

Simple, explicit logging and error handling (e.g., which file was written, how many rows were processed).

4. Safety & IP
Do not reference employer names, internal product metrics, or proprietary dashboards.

Keep KPIs and examples abstract and generic.

When in doubt, choose conservative, generic designs over detailed replicas of real AI Ops setups.

markdown
Copy code
