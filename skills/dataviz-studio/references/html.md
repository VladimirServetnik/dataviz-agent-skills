# Interactive HTML / Dashboard Reference (Antigravity + Standalone)

## 1. Environment & CSP Rules
- **Antigravity (`generative_ui`):** external CDNs (`jsdelivr`, `unpkg`, `cdnjs`) are blocked by CSP; only allowlisted `gstatic` Tailwind is permitted. Draw charts with clean inline **SVG** or **Canvas** (no external Chart.js/Plotly CDN links). Use semantic theme tokens (`--foreground`, `--muted-foreground`, `--border`, `--chart-1..6`), listen to `themechange`, never use `100vh`.
  - `<= 450px` single visual → inline `<agent-embed>` (transparent body, no outer card box).
  - `> 450px` full dashboard → standalone HTML artifact.
- **Standalone browser (Codex / Claude Code):** self-contained single HTML file (inline CSS/JS/SVG) works offline without broken CDNs and can be emailed as an interactive HTML digest.

## 2. Anti-Slop Dashboard UX
- **Layout:** pick 1 pattern — `Metric Grid`, `Metric Table`, `Metric on Row` (sparkline + `Week / WoW / YoY / vs Plan`), or `Metric on Column`. Keep MVD `≤ 5` blocks; eliminate white-card borders around every widget (use unified background + whitespace proximity).
- **Navigation & Controls:** `Left → Top → Top` (sections left, filters top). Prefer **active filter-charts** (clickable horizontal bars with value + Δ% acting as chart + filter + legend) over dropdown stacks.
  - Control choice: multi-select short → Toggle chips, long → Checkbox; single-select page switch → Tabs; 2–5 short → Segmented Control; `>5` → Dropdown.
  - Put filters in the left sidebar **only** if mandatory before viewing; always include a `Reset Filters` button.
- **Header & Tooltips:** top-left title + data freshness timestamp (red if stale) + `ⓘ` metric definitions. Tooltips add context/formulas/click hints — never hide primary takeaways inside tooltips.

## 3. Mandatory Render-View-Fix
Inspect at `1280px` desktop and `390px` mobile (single-column stack, trimmed table columns). Verify contrast `≥4.5:1` text / `≥3:1` UI, zero console errors, zero clipped Cyrillic.
