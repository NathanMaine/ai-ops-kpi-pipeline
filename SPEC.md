# Specification: AI Ops KPI & Evidence Pipeline (Prototype)

## 1. Problem

AI/automation projects benefit from **ongoing visibility** into:

- How often they are used
- What outcomes they produce
- How reliability and quality evolve over time

But in many teams, KPI and evidence capture is:

- Ad hoc and scattered across tools
- Hard to consolidate or trend over time
- Not consistently logged with a clear audit trail

This prototype explores a small **AI Ops KPI & Evidence Pipeline** that:

- Accepts **KPI snapshots** for defined periods
- Appends them to a **metrics log**
- Generates **aggregated views** via simple scripts
- Maintains a minimal **evidence log** for pipeline runs

The goal is to illustrate a **compact pattern** for metrics + evidence, not a full observability stack.

---

## 2. Users and Use Cases

### Users

- **Engineers / operators** running AI or automation workloads who want a small, understandable way to log usage and outcome KPIs.
- **Experimenters** exploring how evidence capture could be wired into AI Ops.

### Primary use cases (first slice)

1. **Record a KPI snapshot**
   - Input: JSON (or similar) describing metrics for a time period (e.g., a day).
   - Output: appended line in a metrics log file (CSV or JSONL).

2. **Generate an aggregated view**
   - Input: parameters describing a time window or slice (e.g., last 7 days).
   - Output: one or more files (CSV/Markdown/JSON) summarizing key metrics and trends.

3. **Evidence logging**
   - Each ingest or aggregation run appends to an evidence log: when it ran, what operation was performed, how many records were affected, optional note.

---

## 3. Inputs and Outputs

### 3.1 KPI Snapshot (Input)

A KPI snapshot represents metrics for a **single time period** (e.g., day or deployment).

Minimum fields:

- `timestamp` or `period_start` and `period_end`
- `system_id` (short identifier for the AI system or project)
- `kpis`: object holding numeric metrics like `requests_total`, `requests_success`, `requests_error`, `latency_p95_ms`, `latency_p99_ms`, `cost_usd` (optional), plus domain-specific counts.

Example JSON snapshot:

```json
{
  "system_id": "governed-llm-gateway",
  "period_start": "2025-01-10T00:00:00Z",
  "period_end": "2025-01-10T23:59:59Z",
  "kpis": {
    "requests_total": 820,
    "requests_success": 790,
    "requests_error": 30,
    "latency_p95_ms": 420,
    "latency_p99_ms": 800,
    "cost_usd": 12.35
  }
}
```

### 3.2 Metrics Log (Output)

The metrics log accumulates snapshots over time. Options:

- CSV file with flattened fields (one row per snapshot), or
- JSONL file with one JSON object per line.

Example CSV columns: `system_id`, `period_start`, `period_end`, `requests_total`, `requests_success`, `requests_error`, `latency_p95_ms`, `latency_p99_ms`, `cost_usd`.

### 3.3 Aggregation (Input/Output)

Aggregation step:

- **Input**: a date range (start/end) or count of most recent entries.
- **Output**: aggregated metrics per system or across systems (totals, means/medians, error rates, simple trend notes).

Outputs can include:

- Aggregated CSV (e.g., one row per system per week)
- Markdown summary (human-readable overview)
- JSON summary for downstream consumption

Example aggregated JSON snippet:

```json
{
  "system_id": "governed-llm-gateway",
  "window_start": "2025-01-01T00:00:00Z",
  "window_end": "2025-01-07T23:59:59Z",
  "aggregates": {
    "requests_total": 5200,
    "requests_error": 120,
    "error_rate": 0.0231,
    "avg_latency_p95_ms": 390,
    "avg_cost_usd": 9.8
  }
}
```

### 3.4 Evidence Log (Output)

Evidence entries can be stored in JSONL or CSV. Fields:

- `timestamp`
- `operation` (e.g., `ingest_snapshot`, `aggregate_window`)
- `system_id` (optional or list)
- `records_written` (e.g., number of log or report entries)
- `window_start` / `window_end` (for aggregations)
- `note` (optional)

Example JSONL line:

```json
{"timestamp":"2025-01-11T09:15:00Z","operation":"aggregate_window","system_id":"*","records_written":3,"window_start":"2025-01-01","window_end":"2025-01-07","note":"weekly summary"}
```

---

## 4. Scope

In scope for the first slice:

- A CLI or small set of scripts that accept KPI snapshot input and append it to a metrics log
- Aggregations over the metrics log for a defined window
- Simple CSV/Markdown/JSON report outputs
- A minimal evidence log for ingest and aggregate operations

Out of scope for the first slice:

- Scheduling (cron/managed schedulers)
- Live dashboards or interactive frontends
- Access control or multi-tenant isolation

---

## 5. Constraints

- Implemented as simple CLI tools or small services (Python or Node/TypeScript are fine)
- Must run locally with minimal setup
- No employer-specific systems, datasets, or metric definitions
- KPIs and examples must remain generic

---

## 6. Implementation & LLM Use (First Slice)

The core pipeline does not require an LLM. It can be implemented with file I/O and simple aggregation.

Optional: use an LLM to generate a natural-language summary of aggregated metrics (Markdown). If used:

- Clearly present numeric metrics
- Ask for short, focused summaries
- Avoid references to specific real organizations

---

## 7. Minimal Acceptable First Slice

Considered “working” when:

- A user can run `ai-ops-kpi ingest --file snapshot.json --metrics-log data/metrics.csv` and see the snapshot appended
- A user can run `ai-ops-kpi aggregate --metrics-log data/metrics.csv --window-start 2025-01-01 --window-end 2025-01-07 --out data/weekly-summary.csv` and get a simple aggregated summary
- Each ingest or aggregate command appends an entry to an evidence log (e.g., `data/evidence.jsonl`)
- README contains basic run instructions

Future enhancements might include multi-system comparisons, plotting, and automation for scheduled runs.
