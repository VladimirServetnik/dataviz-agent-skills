# Excel / Google Sheets Reference (Tables & Charts)

## 1. Seven Rules of Table Structure
1. **Comparable rows only:** never mix countries, regions, and `Total` as equal peer rows.
2. **Left-to-right reading flow:** `Entity → Primary Metric → Comparison (Plan/PY) → Deviation (Δ) → Note`.
3. **Primary metric first:** first numeric column answers the main business question.
4. **Sort by question:** descending for leaders, ascending for worst misses, natural order for ordinal bins (`18–24`, `25–34`).
5. **Group related columns:** keep `Actual | Plan | Δ abs | Δ %` together under a shared super-header.
6. **Separate totals:** visually isolate subtotals/totals with top border, bold, and spacing.
7. **Progressive detail:** move secondary figures into sub-lines (`+8% YoY` muted gray) or collapsible column groups (`Alt + Shift + →`).

## 2. Super-Table Formatting Checklist
- **Header:** clear title + `Updated` date; freeze header row and entity column; remove default sheet gridlines.
- **Typography:** 1 monospace font for numbers (`Roboto Mono` or tabular sans), max 2 weights (regular + bold), size rhythm multiple of 2 (`10–12–14–16 pt`).
- **Alignment:** row labels **left**, numbers **right**, column headers match their column content (numeric headers **right**).
- **Numbers & units:** units in column header (`Revenue, $K`), never repeated per cell; space thousand separators (`1 250 000`); `%` decimals: `>5% → 0`, `1–5% → 1`, `<1% → 2`.
- **Visual accents:** use in-cell **Data Bars** (table-as-barchart when long category labels clip in native charts) and compact sparklines; highlight only deviations or missing values.
- **Chart + Table Combo:** stack the summary chart directly above the detail table aligned to the exact same columns.
