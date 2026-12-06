---
name: ga4-hubspot-mart-modeling
description: Model layered BigQuery SQL data marts combining GA4 (BigQuery Export events_*) and HubSpot CRM data. Use when writing staging/intermediate/mart SQL, handling GA4 late-arriving data and session traffic sources, stitching GA4 to HubSpot without fan-out, controlling BigQuery scan costs, or writing SQL reconciliation tests.
---

# GA4 + HubSpot BigQuery Mart Modeling (SQL Traps & Invariants)

Design clean, cost-controlled, auditable BigQuery marts (`sql/staging` → `sql/intermediate` → `sql/marts`) that power **both** Tableau and the HTML dashboard from a single source of truth. **Profile actual schemas using aggregates only (`COUNT`, null-rate, `APPROX_COUNT_DISTINCT`) — never run `SELECT * LIMIT 10` on PII tables.**

## 1. Layered Architecture (Medallion)

1. **`sql/staging/` (`stg_*`)** — 1:1 with raw sources: types, single canonical timezone, deduplication (`QUALIFY ROW_NUMBER() OVER (...) = 1`), scalar `UNNEST` of GA4 `event_params`.
2. **`sql/intermediate/` (`int_*`)** — Sessionization, identity stitching (GA4 ↔ HubSpot using **only keys verified in Discovery**), attribution logic.
3. **`sql/marts/` (`mart_*`)** — Partitioned (`report_date`), clustered, pre-aggregated business tables consumed directly by Tableau and the HTML dashboard.
   - Store **additive numerators and denominators** (`deals_won`, `leads`, `won_revenue`) — **never** pre-bake static WoW/MoM `%` or ratio columns that break when filtered in Tableau/HTML.

## 2. GA4 BigQuery Export Traps (Critical)

- **Cost guardrails:** Never `SELECT *` on `events_*`. Always filter `_TABLE_SUFFIX BETWEEN FORMAT_DATE('%Y%m%d', @start_date) AND FORMAT_DATE('%Y%m%d', @end_date)`, estimate cost with `bq query --dry_run`, and set `--maximum_bytes_billed` in `~/.bigqueryrc`.
- **72-hour late-arriving data window:** GA4 BigQuery Export updates daily tables up to **72 hours retroactively**. Incremental models MUST reprocess at least the last **3–4 days** (`MERGE` or partition overwrite), never just `yesterday`.
- **Intraday deduplication:** When querying `events_*` + `events_intraday_*`, exclude dates already finalized in `events_*`.
- **Traffic source trap:** `traffic_source.*` in GA4 export is **first-touch user acquisition**, NOT session source! For session-level attribution use `session_traffic_source_last_click` (when available) or reconstruct from `collected_traffic_source` / event-level `utm_*` params.
- **Session key & non-additivity:** `ga_session_id` alone is not unique — use `CONCAT(user_pseudo_id, '-', CAST(ga_session_id AS STRING))`. Note in `METRICS_CONTRACT.md` that `COUNT(DISTINCT session_key)` is **non-additive across days** (midnight-spanning sessions + GA4 UI HyperLogLog approximation mean slight variance vs GA4 UI is expected).
- **Scalar `UNNEST`:** Extract params via `(SELECT value.string_value FROM UNNEST(event_params) WHERE key = '...')`, never `CROSS JOIN UNNEST` on the whole table.

## 3. GA4 ↔ HubSpot Stitching, Cohorts & Fan-Out Protection

- **Build match tiers strictly from keys verified in Discovery** (e.g., deterministic ID / `email_sha256`, click ID `hs_google_click_id`, or CRM fallback `hs_analytics_source`).
- **Keep `unmatched` explicit (`LEFT JOIN`):** Never inner-join HubSpot deals to GA4 sessions — preserve unmatched CRM deals under `match_tier = 'unmatched'` so revenue conservation holds.
- **Do NOT conflate CRM UTM fallback with deterministic GA4 match rate:** Report `deterministic_match_rate` separately from `crm_utm_fallback_rate`.
- **Anti-Fan-Out Rule:** Never join N sessions directly to M deals without selecting 1 winning touchpoint (`QUALIFY ROW_NUMBER() = 1`) or fractional weights summing strictly to `1.0` per deal.
- **Date-Semantics / Cohort Discipline:** Never divide daily `deals_won` (by `closedate`) by daily `leads` (by `createdate`) and call it `Lead → Won CVR`! Document in `docs/METRICS_CONTRACT.md` whether each metric is **activity-date** (revenue by `closedate`) or **cohort-date** (conversion of leads created in period X).

## 4. Mandatory SQL Data Quality Tests (`sql/tests/`)

1. `test_no_duplicate_pks.sql` — grain uniqueness on every `mart_*` table.
2. `test_revenue_reconciliation.sql` — `ABS(SUM(mart_won_revenue) - SUM(stg_hubspot_won_revenue)) < 0.01` (with `unmatched` bucket included).
3. `test_freshness.sql` — latest `report_date` in GA4 and HubSpot within SLA.
4. `test_null_critical_fields.sql` — no NULL dates, negative counts, or orphaned IDs.
5. `test_match_rate_report.sql` — breakdown by `match_tier` (`deterministic` vs `fallback` vs `unmatched`).
