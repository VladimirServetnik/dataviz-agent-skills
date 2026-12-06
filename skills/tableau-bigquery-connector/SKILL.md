---
name: tableau-bigquery-connector
description: Connect Tableau and HTML dashboards to BigQuery marts with zero metric drift, low query cost, and clean visual architecture. Use when configuring BigQuery-to-Tableau connections/extracts, working with tableau-ai-skill (.twb) + twb_audit.py, exporting JSON/inline data for HTML dashboards, or verifying metric parity.
---

# Tableau + HTML Dashboard over BigQuery Marts

Ensure **Tableau** and the **HTML dashboard** read from the exact same BigQuery marts (`mart_*`), stay fast and cheap, and maintain verifiable metric parity.

## 1. Single Source of Truth (Zero Metric Drift)

- **Never put core business logic exclusively in Tableau Calculated Fields or client-side JS.**
- Store **additive numerators and denominators** in `mart_*` (`won_deals`, `leads`, `won_revenue`) so both Tableau and HTML compute `SUM(won_deals) / NULLIF(SUM(leads), 0)` — never `AVG(win_rate)`.
- Document in `docs/METRICS_CONTRACT.md` for every metric: **exact SQL formula**, **additive? (`yes`/`no`)**, **date semantics (`activity` vs `cohort`)**, **source column**, currency, and timezone.

## 2. Tableau ↔ BigQuery Connection & Refresh Rules

1. **Connect ONLY to `mart_*` tables** (partitioned by `report_date`, clustered by primary filter dimensions). Never point Tableau at raw `events_*` or `raw_*`.
2. **Billing & Security:** Specify **Billing Project** vs **Data Project** explicitly, enforce Standard SQL, grant the Tableau Service Account read-only (`bigquery.dataViewer`) strictly on the `marts` dataset (never `raw_*`), and use embedded service credentials on Tableau Server/Cloud (never personal usernames).
3. **Full Refresh vs Incremental Extract (Critical Trap):**
   - **Default to Full Extract Refresh** for daily/marketing marts (tens of thousands to a few million rows). **Do NOT use Tableau Incremental Refresh (`report_date > max`)** when GA4 (72h late data) or HubSpot (deal stage/amount edits) mutate past dates — incremental extract silently drops retroactive updates and breaks parity!
   - Use **Live** only if intraday real-time is mandatory AND the mart has `require_partition_filter = true` + BI Engine.
4. **Workbook Workflow (with `tableau-ai-skill` + `dataviz-studio`):**
   - Apply `dataviz-studio/references/tableau.md` overrides to `tableau-ai-skill` defaults (unified white canvas, no card-box clutter, active filter-charts, single accent color, `Reset Filters`, freshness timestamp).
   - Always audit `.twb` with:
     `python3 .agents/skills/dataviz-roast/scripts/twb_audit.py summary path/to/file.twb`
     Verify zero `raw_or_events_tables`, zero `dual_axis_sheets`, zero `avg_of_ratio_calcs`, and `has_embedded_username == false`.

## 3. HTML Dashboard Data Delivery (No CORS Traps)

- **Pattern A (Self-Contained Embedded Snapshot — default):** A build script queries `mart_*` once, writes `dashboard/data/summary.json` (no PII!), AND embeds it inline into `<script type="application/json" id="dashboard-data">` in `dashboard/index.html` so opening via `file://` works with zero CORS errors.
- **Pattern B (Local / Cloud Run API):** Serve via `python3 -m http.server` (local dev) or a parameterized FastAPI/Cloud Run endpoint with caching and strict date-range limits. Never expose GCP credentials in browser JS.
- Client-side JS filtering may only re-aggregate metrics marked **`additive: yes`** in `docs/METRICS_CONTRACT.md`.

## 4. Executable Parity & Visual Verification

1. **Automated BQ ↔ HTML Parity (`./verify.sh`):** Compare 5 key KPIs for a fixed date window between BigQuery `mart_*` and `dashboard/data/summary.json` (tolerance `0.00`).
2. **Tableau Parity:** Export view CSV via `tabcmd export --csv` (if available) for automated diff; otherwise log an explicit **manual Tableau parity check** in `HANDOFF.md` — never fabricate Tableau verification results.
3. **DataViz & Render Check:** Run `$dataviz-roast` on the HTML dashboard and `.twb`, plus headless Playwright check (`1280px` & `390px`, zero console errors, worst-case values via `$break-ui`).
