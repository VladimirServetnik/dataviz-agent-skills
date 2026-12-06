# DataViz Agent Skills

Portable [Agent Skills](https://agentskills.io) for building and auditing decision-first charts, tables, and BI dashboards in **Codex**, **Antigravity**, and **Claude Code** (`Python`, `HTML/JS`, `Tableau`, `Excel`).

## Included Skills

- **`skills/dataviz-studio`** — Decision-first chart, table, funnel (Spark Funnel), Plan-vs-Actual (IBCS), cohort, A/B, and BI dashboard design without AI dashboard slop. Includes stack references (`html.md`, `tableau.md`, `python.md`, `excel.md`, `patterns.md`) and `assets/clean_bi.mplstyle`.
- **`skills/dataviz-roast`** — Ruthless chart, slide, screenshot, HTML dashboard, and Tableau `.twb` audit (Bertini Sanity Check, C3 + Nielsen heuristics, 5-step QA, and token-safe `scripts/twb_audit.py`).

## Install

```bash
npx skills add VladimirServetnik/dataviz-agent-skills
```

Or copy `skills/dataviz-studio` and `skills/dataviz-roast` directly into `.agents/skills/`.
