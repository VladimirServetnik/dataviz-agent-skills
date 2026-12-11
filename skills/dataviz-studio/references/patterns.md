# Chart, Table, Funnel & Plan-vs-Actual Patterns

Distilled practitioner patterns for high-signal BI visuals (IBCS, Spark Funnels, Executive Tables, A/B & Cohort views).

## 1. Funnels (Marketing & Product)
- **Default choice — Spark Funnel:** horizontal bar per funnel stage (absolute volume + step-to-step `%` conversion) paired with a mini sparkline of each step's conversion trend over time so drops are spotted immediately.
- **Alternative — BANs + Decomposition:** top-row stage KPIs with conversion arrows between them + segment breakdown bar chart below (cross-filtered by click).

## 2. Plan vs Actual & YoY Comparisons (IBCS-Inspired)
- **KPI block layout:** show Actual prominently and Plan after a `/` in muted gray at half the primary font size; pair with a compact bullet/progress bar (`%` of plan). Show **run rate** as absolute value + `%` of plan (green above plan, red below); omit run rate when it cannot be computed.
- Visually distinguish Plan vs Actual (muted wide background bar, hollow outline, or bullet marker for Plan; solid bar for Actual; dashed line for Plan on time series).
- Always show **both relative `%` and absolute `Δ`** with explicit `Δ` sign.
- Neutral gray when on target; **single accent color only on misses/deviations** (cleaner and more colorblind-safe than red-yellow-green traffic lights).
- Proven YoY bar layouts: **Bar-in-Bar** (narrow current over wide muted prior), **Bullet**, **Candlestick delta**, or **Horizontal Waterfall**.

## 3. Line Charts & Distributions
- Line charts do **not** require a zero Y-axis if zero flattens real movement (unlike bar charts, which MUST start at 0). Aim for ~45° average slope.
- **No spaghetti:** split `>3–4` lines into **small multiples** on a shared Y scale.
- Use **Index to 100** (`Current / Initial × 100`) when comparing growth rates across different scales; use **Step charts** for discrete jumps (pricing, rates); use **Cycle plots** for seasonality.
- Never break an axis for outliers — use a **Zoom-In** secondary panel for small categories.

## 4. Cohorts, Heatmaps & A/B Tests
- **Cohort retention heatmaps:** color cells by **deviation from the column (period) average**, not raw `%`, so strong/weak cohorts pop out. **Never color the `Total` column or row.**
- **A/B tests:** control group is always **neutral gray**; show pre-test baseline + vertical test-start line; bar charts start at 0; in result tables, color green/red **only for statistically significant** effects (gray/black otherwise), with `Lift/Δ` column before `p-value`; separate primary vs guardrail metrics.

## 5. Executive Tables

- When the metric has no prescribed precision, format percentages by magnitude: over 5% with 0 decimals, 1–5% with 1, and below 1% with 2.
- Strict left-to-right flow: `Object → Primary Metric → Comparison → Deviation (Δ) → Note`.
- Keep all rows at the same hierarchy level (separate totals visually with a divider and bold weight).
- Use `tabular-nums` (or monospace font) for numbers, right-aligned with space thousands separators; units in column headers; secondary context (`+8% YoY`) muted in sub-line or tooltip.
- Place combo `Chart + Table` stacked vertically on the **exact same column grid**.
