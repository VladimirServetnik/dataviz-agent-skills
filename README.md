# DataViz & Analytics Agent Skills

Portable [Agent Skills](https://agentskills.io) for **OpenAI Codex**, **Antigravity**, and **Claude Code** covering GA4 + HubSpot → BigQuery → Tableau + Interactive HTML Dashboards.

## Included Skills (5)

| Skill | Purpose |
|---|---|
| `dataviz-studio` | Decision-first charts, Spark Funnels, IBCS Plan-vs-Actual, tables, HTML/JS, Python, Excel, and `tableau-ai-skill` design overrides |
| `dataviz-roast` | Ruthless audit (Bertini Sanity Check, C3 + Nielsen, 5-step QA) + namespace-safe `scripts/twb_audit.py` (dual-axis, raw/non-mart tables, `AVG(ratio)`, live/extract, fonts, Apply buttons) |
| `hubspot-to-bigquery-etl` | HubSpot v3/v4 API traps (`lastmodifieddate` vs `hs_lastmodifieddate`, Search API 5 req/s & missing `archived=true`, `hs_merged_object_ids`, `amount_in_home_currency`, staging + `MERGE`) |
| `ga4-hubspot-mart-modeling` | GA4 BigQuery Export traps (72h late data, `session_traffic_source_last_click`, non-additive sessions), fan-out protection, cohort vs activity dates, SQL reconciliation tests |
| `tableau-bigquery-connector` | `mart_*`-only connection, Full Extract vs Incremental trap, billing/data project separation, CORS-safe embedded HTML JSON, executable parity checks |

## Non-Interactive Install (Codex)

```bash
npx skills add VladimirServetnik/dataviz-agent-skills -a codex -y
```

Or install specific skills:

```bash
npx skills add VladimirServetnik/dataviz-agent-skills \
  --skill dataviz-studio \
  --skill dataviz-roast \
  --skill hubspot-to-bigquery-etl \
  --skill ga4-hubspot-mart-modeling \
  --skill tableau-bigquery-connector \
  -a codex -y
```
