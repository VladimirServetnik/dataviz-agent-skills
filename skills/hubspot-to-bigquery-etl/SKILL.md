---
name: hubspot-to-bigquery-etl
description: Extract HubSpot CRM objects (contacts, deals, companies, owners, pipelines) and v4 associations into BigQuery reliably and idempotently. Use when building or debugging HubSpot ingestion scripts, handling rate limits, incremental sync, soft-deletes/merges, PII hashing, or loading HubSpot data into raw BigQuery tables.
---

# HubSpot → BigQuery ETL (API Traps & Production Rules)

Build idempotent, cost-safe Python ingestion pipelines from HubSpot CRM API v3/v4 into BigQuery `raw_hubspot_*` tables. **Always inspect actual portal properties first via `/crm/v3/properties/{object}` — never assume custom field names exist.**

## Non-Negotiable API & Data Traps

1. **Auth & Secrets:** Read `HUBSPOT_ACCESS_TOKEN` (Private App token) from environment variables or Secret Manager. Never hardcode tokens or commit `.env` / GCP keys.
2. **Rate Limits (Two Separate Buckets!):**
   - Standard CRM endpoints: 100–190 req / 10s depending on tier.
   - **CRM Search API (`/crm/v3/objects/*/search`):** much stricter (**~5 req/s**, max **200 records/page**, hard cap **10,000 results/query**).
   - Always implement exponential backoff with jitter on `HTTP 429` / `5xx`, honoring `Retry-After`, and pass explicit `properties=` lists.
3. **Incremental Sync, Soft-Deletes & Merges (Critical Traps):**
   - **Different modified-date field per object:** Contacts use `lastmodifieddate`; Deals & Companies use `hs_lastmodifieddate`.
   - Sort Search API results `ASC` by the modified timestamp and apply a **5–10 minute watermark overlap** to account for HubSpot search index lag. Chunk time windows if a range exceeds 9,500 records.
   - **Search API NEVER returns `archived=true` records.** Run a periodic list fetch with `archived=true` to mark `is_archived = TRUE` so deleted deals do not linger as active revenue. Also track `hs_merged_object_ids` so merged contacts/deals are not double-counted.
4. **Currency & Lifecycle Fields:**
   - For multi-currency portals, always extract `amount_in_home_currency` and `deal_currency_code` alongside `amount`.
   - If reporting MQL/SQL/lifecycle milestones, inspect and extract actual `hs_v2_date_entered_*` / `hs_lifecyclestage_*_date` properties.
5. **Associations (v4 API):**
   - Fetch `contacts ↔ deals` and `deals ↔ companies` via `/crm/v4/associations/{from}/{to}/batch/read` (batches of 100 IDs).
   - Store in separate bridge tables (`raw_hubspot_deal_contacts`) — never flatten many-to-many relations into comma-separated strings.
6. **GA4 Join Keys & PII Hygiene:**
   - Discover actual attribution properties via `/crm/v3/properties/{object}` first. Standard HubSpot fields include `hs_analytics_source`, `hs_analytics_source_data_1/2`, `hs_analytics_first_url`, `hs_google_click_id`; fields like `utm_*`, `gclid`, or `ga_client_id` are custom properties (and `hubspotutk` is not exposed as a standard CRM v3 property).
   - Compute deterministic `email_sha256` (`TO_HEX(SHA256(LOWER(TRIM(email))))` in BigQuery or `hashlib.sha256(...).hexdigest()` in Python) and **never pull raw PII columns into LLM context during profiling**.
7. **Idempotent BigQuery Loading (No Streaming Inserts):**
   - Load batch NDJSON/Parquet into a staging table with `WRITE_TRUNCATE`.
   - Run BigQuery `MERGE` into the target table **clustered by primary key** (`contact_id`, `deal_id`, `company_id`) — do not partition `raw` by mutable `updated_at` (breaks `MERGE` pruning).
   - Never use `insert_rows_json` streaming inserts for batch ETL (streaming buffer blocks `MERGE`/`DELETE` and costs more).

## Verification Checklist Before Finishing

- [ ] Dry-run with `--limit 100` succeeds without 429 errors.
- [ ] Re-running the same sync twice produces **0 duplicate primary key rows** in BigQuery.
- [ ] Watermark state is saved only **after** BigQuery `MERGE` succeeds.
- [ ] Active vs archived counts and Closed Won `SUM(amount_in_home_currency)` reconcile with HubSpot UI (within timezone boundary).
