# Python DataViz Reference (`matplotlib` / `plotly`)

## 1. Style-as-Code Setup
- Always apply `plt.style.use("<path>/assets/clean_bi.mplstyle")` at script start.
- Never use rainbow categorical defaults when highlighting deviations: neutral bars `#98A2B3`, negative/problem `#DC2626` (or positive `#059669`), primary focus `#2563EB`.

## 2. Chart-Specific Rules
- **Bar charts:** start Y/X axis at `0` (use zoom-in subplot for outliers, never broken axis); bar gap `30–50%` of bar width (`width=0.65`); remove gridlines & value axis when direct labels are placed on bars; flip to horizontal (`barh`) whenever labels exceed ~10 chars so no text is rotated.
- **Line charts:** Y-axis does not require `0` if zero hides real variation; target ~45° average slope; max `3–4` lines per panel — above that, use small multiples (`fig, axes = plt.subplots(...)`); direct-label line ends instead of a detached legend.
- **Plan vs Actual:** show both `Δ abs` and `Δ %`; gray wide bar (plan) behind narrower actual bar (accent only on miss), or solid actual line over dashed gray plan line.
- **A/B tests:** control group always neutral gray (`#98A2B3`), test groups accented, vertical dashed line at test start showing pre-test parity, bar charts from `0`, gray out non-significant results.
- **Cohorts / Heatmaps:** color retention cohorts by deviation from column mean (not raw `%`); never color the `Total` column; cell borders in background color (`white`).
- **Scatterplots (overplotting):** use `alpha=0.4` or hollow circles (`facecolors='none'`), 2D hexbin, or density contours — never add random jitter on a 2D scatterplot.

## 3. Mandatory Render-View-Fix
Save PNG (`200 dpi`), open it with vision (`read_file`), and verify: zero overlapping labels, readable Cyrillic, explicit units in title/subtitle, incomplete periods annotated (dashed line + note).
