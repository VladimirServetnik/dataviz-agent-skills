---
name: dataviz-studio
description: Design and build charts, KPI tables, executive slides, and dashboards in HTML, Tableau, Python, or spreadsheets.
---

# DataViz Studio

- Confirm audience, decision, grain, formulas, exclusions, and incomplete periods. For a refresh, start from the approved artifact and preserve its design and metric semantics.
- Sketch `block → question → takeaway → action`. Start with up to five primary blocks and put the key KPI first.
- Use bars for discrete comparisons, lines for trends, small multiples beyond four lines, and diverging bars for deltas. Show both absolute and relative plan comparison. Give WoW/MoM percentages trend context. See [patterns](references/patterns.md) for funnels, plan comparisons, cohorts, A/B tests, and executive tables.
- Start bars at zero. Avoid dual, broken or inverted axes, unnormalized maps, scatter jitter, rotated labels, multicolor bars, and pies in interactive dashboards or with more than four slices. Keep totals neutral and A/B emphasis for significant differences.
- Use one typeface, tabular numbers, right-aligned numeric columns, consistent units and precision, and a semantic accent for deviations. Keep legends in series order and titles tied to the takeaway.
- Keep a restrained layout: align dimensions of side-by-side charts, use subtle corner rounding, omit decorative banners/borders and unnecessary gridlines, show direct values where legible, and sort ranking bars largest to smallest. Assign a fixed color per category independent of filters, sorting, or chart position (use 60% brightness for product-colored bars when requested).

## Build and inspect

- **HTML** — [delivery, recurring KPI profile and shared smoke](references/html.md).
- **Tableau** — [compiler, design overrides and workbook checks](references/tableau.md).
- **Python** — [rendering](references/python.md) and [style](assets/clean_bi.mplstyle). Inspect the PNG for collisions, clipping and broken glyphs.
- **Excel / Sheets** — [spreadsheet guidance](references/excel.md).

Inspect rendered output at desktop and mobile widths before handoff (totals, filters, empty states, color stability). Fix defects and rerun affected checks. Use `dataviz-roast` for a dedicated audit and the connector for cross-system parity.
