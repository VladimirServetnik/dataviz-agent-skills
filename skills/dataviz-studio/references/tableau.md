# Tableau Reference (Companion to `TomerMoskov/tableau-ai-skill`)

## 1. Workflow and Interop
`dataviz-studio` owns product logic, encoding and visual design. For a standard dashboard supported by the compiler, use the JSON spec; for advanced Tableau features or unsupported structures, use `tableau-twb` (`tableau-ai-skill`) for XML generation and structural validation. Inspect the result in Tableau: structural validation does not establish that the workbook renders correctly or connects to its data.

1. Draft `dashboard_spec.json` using the skill's `assets/dashboard_spec.example.json` as a starting point. Define the datasource, fields, filters and worksheets for the actual dashboard.
2. From the project directory, compile and run the built-in structural checks using the installed skill path:
   ```bash
   python3 "$HOME/.codex/skills/dataviz-studio/scripts/spec_to_twb.py" build dashboard_spec.json --out dashboard.twb
   ```
   For Claude Code, use `$HOME/.claude/skills/dataviz-studio/scripts/spec_to_twb.py` instead.
3. Audit the workbook using the corresponding installed `dataviz-roast/scripts/twb_audit.py`, then open and inspect it in Tableau. Keep the design overrides below when using `tableau-twb`.

## 2. Mandatory Overrides of `tableau-ai-skill` Defaults
Override these Phase 1f / Phase 2 defaults before approving Gate 1 & Gate 2 in `tableau-twb`:
1. **No card-box clutter:** replace default `#F0F3FA` canvas + `#FFFFFF` card boxes + `#6F91DB` header with a unified clean white background (`#FFFFFF`) and whitespace proximity («highlighting everything highlights nothing»).
2. **Filters NOT left by default:** move optional filters from the left sidebar to the top header (≤5 filters) or replace them with **active filter-charts** (Dashboard Filter Actions). Reserve left sidebar only for mandatory filters or 1st-level navigation.
3. **One accent color for deviations:** replace multi-color defaults with neutral gray (`#98A2B3`) + single semantic accent (`#DC2626` misses / `#2563EB` focus).
4. **Reset button & freshness:** include a `Reset Filters` action and `Data Updated` timestamp in the top header; display active/hidden filter states in chart subtitles.

## 3. Tableau Engineering Hygiene & "Golden Hacks"
- **Naming & folders:** `Sales PY`, `Sales vs PY, %`, mark parameterized fields (`w param`); split complex calcs into numbered folders (`1.1`, `1.2`); comments explain **WHY**, not WHAT; name sheets `KPI Sales`, `Bar Region` and match tab colors to dashboard tabs.
- **4 Golden Hacks:** (1) blank objects for padding/proximity, (2) separate text boxes for 80% of chart titles, (3) reference lines to sync axes across sheets, (4) `CASE WHEN x > 0 THEN '▲' ELSE '' END` for dynamic colored arrows.
- **Safe `.twb` maintenance & audit:** inspect/batch-edit `.twb` (XML only, no data/credentials — never `.twbx`) via `python3 "$HOME/.codex/skills/dataviz-roast/scripts/twb_audit.py" summary <file.twb>` (or use the Claude skill path; `patch` supports `--enable-apply` / `--font`).
- **Performance & Refresh:** connect ONLY to pre-aggregated `mart_*` tables (never raw `events_*`), prefer tall tables over wide, and use **Full Extract Refresh** (not incremental `date > max`) whenever upstream GA4/CRM rows can change retroactively.
