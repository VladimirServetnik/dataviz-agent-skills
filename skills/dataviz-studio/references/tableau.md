# Tableau Reference (Companion to `TomerMoskov/tableau-ai-skill`)

## 1. Token-Efficient Workflow (`dashboard_spec.json` → `.twb`) & Interop
Never write 400 lines of `ElementTree` XML boilerplate from scratch or load multi-thousand-word manuals into context for standard dashboards:
1. Draft a compact `dashboard_spec.json` (~50–80 lines; see `assets/dashboard_spec.example.json`) with `meta`, `datasource` (`excel`/`csv`/`database`/`sqlproxy`), `calculated_fields`, `global_filters`, and `worksheets` (`grid.row/col/col_span`).
2. Compile and L1-validate deterministically:
   ```bash
   python3 scripts/spec_to_twb.py build dashboard_spec.json --out dashboard.twb
   ```
3. Audit without loading raw XML: `python3 ../dataviz-roast/scripts/twb_audit.py summary dashboard.twb`.
4. **Interop with `TomerMoskov/tableau-ai-skill` (`tableau-twb`):** invoke `tableau-twb` only when extending the generated `.twb` with advanced Tableau-specific features (complex LODs, Hyper/REST API publishing, custom mark layouts). Always keep `dataviz-studio` design overrides below.

## 2. Mandatory Overrides of `tableau-ai-skill` Defaults
Override these Phase 1f / Phase 2 defaults before approving Gate 1 & Gate 2 in `tableau-twb`:
1. **No card-box clutter:** replace default `#F0F3FA` canvas + `#FFFFFF` card boxes + `#6F91DB` header with a unified clean white background (`#FFFFFF`) and whitespace proximity («highlighting everything highlights nothing»).
2. **Filters NOT left by default:** move optional filters from the left sidebar to the top header (≤5 filters) or replace them with **active filter-charts** (Dashboard Filter Actions). Reserve left sidebar only for mandatory filters or 1st-level navigation.
3. **One accent color for deviations:** replace multi-color defaults with neutral gray (`#98A2B3`) + single semantic accent (`#DC2626` misses / `#2563EB` focus).
4. **Reset button & freshness:** include a `Reset Filters` action and `Data Updated` timestamp in the top header; display active/hidden filter states in chart subtitles.

## 3. Tableau Engineering Hygiene & "Golden Hacks"
- **Naming & folders:** `Sales PY`, `Sales vs PY, %`, mark parameterized fields (`w param`); split complex calcs into numbered folders (`1.1`, `1.2`); comments explain **WHY**, not WHAT; name sheets `KPI Sales`, `Bar Region` and match tab colors to dashboard tabs.
- **4 Golden Hacks:** (1) blank objects for padding/proximity, (2) separate text boxes for 80% of chart titles, (3) reference lines to sync axes across sheets, (4) `CASE WHEN x > 0 THEN '▲' ELSE '' END` for dynamic colored arrows.
- **Safe `.twb` maintenance & audit:** inspect/batch-edit `.twb` (XML only, no data/credentials — never `.twbx`) via `.agents/skills/dataviz-roast/scripts/twb_audit.py summary <file.twb>` (and `patch` for `--enable-apply` / `--font`).
- **Performance & Refresh:** connect ONLY to pre-aggregated `mart_*` tables (never raw `events_*`), prefer tall tables over wide, and use **Full Extract Refresh** (not incremental `date > max`) whenever upstream GA4/CRM rows can change retroactively.
