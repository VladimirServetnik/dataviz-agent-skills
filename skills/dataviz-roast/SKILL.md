---
name: dataviz-roast
description: Use when auditing, critiquing, or refactoring an existing chart, slide, screenshot (/ss), HTML dashboard, or Tableau .twb workbook to catch misleading visuals, neuroslop, metric drift, and clutter.
---

# DataViz Roast — Ruthless Chart & Dashboard Audit

Judge visual choices by the decisions they support. Appearance alone earns no credit.

## 1. Deception & Sanity Check
Inspect explicitly for manipulations LLMs miss by default:
- Truncated or inverted Y-axis on bar charts; broken Y-axis instead of Zoom-In; arbitrary dual Y-axes.
- Unnormalized choropleths (population map trap, XKCD #1138); bubble encoded by radius instead of area.
- **Silent metric drift (Bertini Sanity Check):** check sample/grain, collection accuracy, derived formulas, and cross-source consistency — flag numbers contradicting each other across KPI cards/charts, missing exclusions, or unannotated incomplete trailing periods.
- **Naked deltas & misleading heatmaps:** flag standalone WoW/MoM `%` without a sparkline beside it, colored `Total` rows/columns in heatmaps, or non-significant A/B cells colored red/green.
- Rainbow "sausage" bars, `>3–4` spaghetti lines (demand small multiples), pie charts `>4` slices, rotated axis labels, low contrast (`<4.5:1` text / `<3:1` UI), mismatched legend order.

## 2. Surgery Table (Core Output)
For dashboards/slides, output a strict decision table:
`| Element | Question Answered | Possible Takeaway | User Action | Verdict (KEEP / FIX / CUT) |`
- No clear takeaway or duplicates a neighbor → **CUT**.
- Primary question requires scrolling to a bottom table or tweaking a stack of filters → **Broken layout (FIX)**.

## 3. C3 + Nielsen + 5-Step QA Check
- **Clean / Consistent / Comprehensible:** one color = one meaning; titles state takeaways; units in headers; white-card border clutter removed.
- **Nielsen:** freshness timestamp (red if stale), `Reset Filters`, plain business language, active/hidden filters stated in subtitles, no critical info hidden in tooltips.
- **5-Step Dashboard QA:** visual inspection → click every interaction → reconcile key totals against an independent source → test extreme/empty filter combinations → check load speed.

For HTML, use the [shared smoke rules](../dataviz-studio/references/html.md) from the installed Studio skill. Reuse matching browser evidence. Keep the decision table, independent reconciliation and any uncovered five-step QA. If Studio is unavailable, record browser evidence locally.

## 4. Token-Safe `.twb` Audit (Never Read Raw XML)
For Tableau `.twb` files (reject `.twbx` with embedded data), set `ROAST_DIR` to the directory containing the `SKILL.md` your client loaded and run:
```bash
python3 "$ROAST_DIR/scripts/twb_audit.py" summary path/to/file.twb
```
Checks dual-axis shelves/panes, raw/non-`mart_*` tables, `AVG([ratio])` calcs, live vs extract, embedded usernames, multi-select filters missing Apply, and font sprawl. Use `patch` (`--enable-apply`, `--font`) for namespace-safe XML fixes instead of editing XML in the LLM context.
