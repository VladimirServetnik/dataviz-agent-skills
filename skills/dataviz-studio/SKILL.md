---
name: dataviz-studio
description: Use when creating charts, data tables, executive slides, or interactive BI dashboards in Python, HTML/JS, Tableau, or Excel, or when turning raw datasets into decision-ready visuals without AI dashboard slop.
---

# DataViz Studio — Decision-First Charts & Dashboards

Portable across **OpenAI Codex, Antigravity, and Claude Code** (`Python`, `HTML`, `Tableau`, `Excel`).

## 1. Anti-Slop & Grain Gate (Before Code)
- **Ask, never invent:** confirm audience, decision supported, metric formulas, exclusions (returns/cancellations/test rows), and incomplete trailing periods.
- **Single-number rule:** 1 number → plain KPI; `%` out of 100% → number + progress bar. Never show naked WoW/MoM `%` without a sparkline beside it (masks rebound after a dip).
- **Dashboard skeleton first:** before layout/code, output `block → question → takeaway → action`, then trim to **MVD ≤ 5 blocks** (`Overview → Zoom & Filter → Details-on-demand`), structured for F-pattern reading (top-left = primary KPI).

## 2. Encoding & Visual Rules
- **Chart from question:** trend → line (`>3–4` lines → **small multiples**, never spaghetti); denoised → moving average over muted raw line; Δ% → diverging bar from `0%`; Plan vs Actual / YoY → Bar-in-Bar / Bullet / Candlestick showing **both `%` and absolute `Δ`**; funnel → **Spark Funnel** (stage bars + per-step conversion sparklines); MTD/QTD/YTD → running sum; categories → horizontal bar (30–50% gap, never lines); cohorts → color by deviation from column mean (**never color Total**).
- **Hard bans:** no dual Y-axes (stack aligned charts or index to `100`), no broken Y-axis (use Zoom-In panel), no pies `>4` slices or in interactive dashboards, no unnormalized choropleths (XKCD #1138), no 2D-scatter jitter, no inverted Y-axis, no rainbow "sausage" bars, no rotated axis labels.
- **Tables & Style:** column order `Object → Primary Metric → Comparison → Δ → Note`; never mix hierarchy levels in one row block; 1 sans-serif + `tabular-nums` / monospace for numbers; size scale ×2; left-align text, right-align numbers & numeric headers; **1 accent color for deviations** (rest neutral gray; A/B control always gray, color only statistically significant cells); legend order matches plotted series; dates `1 Jan'25`; `%` decimals `>5%→0`, `1–5%→1`, `<1%→2`. Title states the takeaway.

## 3. Load Matching Stack Reference (+ `patterns.md` when needed)
- Python (`matplotlib`/`plotly`) → `references/python.md` (+ `assets/clean_bi.mplstyle`)
- HTML / standalone dashboard → `references/html.md`
- Tableau (`.twb` / `tableau-ai-skill`) → `references/tableau.md`
- Excel / Google Sheets → `references/excel.md`
- Also load `references/patterns.md` when building funnels, Plan-vs-Actual/YoY, cohorts, A/B tables, or executive tables.

## 4. Mandatory `Render → View → Fix`
Never deliver an uninspected visual:
- **Python:** render PNG and inspect visually for clipped labels, collisions, or broken Cyrillic.
- **HTML:** run a headless Playwright check at `1280px` desktop and `390px` mobile (saving screenshots + asserting zero `console.error` / `pageerror`) — if Playwright is unavailable in the sandbox, state that explicitly and provide a 1-command `python3 -m http.server` smoke-check command for manual inspection.
