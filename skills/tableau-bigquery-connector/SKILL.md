---
name: tableau-bigquery-connector
description: Connect Tableau and HTML to BigQuery marts and verify cross-system metric parity.
---

# Tableau + HTML over BigQuery

## Source and connection

- Both outputs read the same `mart_*`, never raw tables. Keep core logic in the mart. Use additive inputs and ratios of sums. Document exact formula, grain, additivity, activity/cohort date, source, currency and timezone in the metric contract.
- Specify billing and data projects. Use Standard SQL, date partitions, clustering for key filters and dataset-scoped read-only service access. Keep service credentials on Tableau Server/Cloud and out of browser JS.
- Default to full extracts when GA4 or HubSpot can revise historical rows. A date-watermark incremental refresh misses revisions. Use live only for required intraday reporting with required partition filters and BI Engine.
- Follow Studio's [Tableau reference](../dataviz-studio/references/tableau.md). Audit `.twb` using Roast's [installed summary command](../dataviz-roast/SKILL.md). Expect zero raw tables, dual axes, averaged ratios and embedded usernames. Open the workbook in Tableau and record render and connection status separately.

## Delivery and parity

- Export aggregate, non-PII data once. Embed it for direct file opening or serve it over HTTP/API. Follow Studio's [HTML reference](../dataviz-studio/references/html.md) for delivery and shared smoke.
- In `./verify.sh`, independently compare five key KPIs in the BigQuery mart and HTML payload on a fixed window and filters (exact by default, documented tolerance where applicable). Check rendered values for the same slice. Agreement between rendered values and the payload verifies display for that slice only. Source parity requires the independent mart comparison.
- Compare Tableau view CSV via `tabcmd` when available. Otherwise record a manual comparison in `HANDOFF.md` with expected and observed values for the same slice. Mark unavailable checks unverified.
- Reuse matching HTML smoke evidence and fill gaps (use `break-ui` for stress fixtures when needed). If Studio or Roast is unavailable, record missing checks explicitly and mark unsupported checks unverified. For a visual audit, retain Roast's decision table.
