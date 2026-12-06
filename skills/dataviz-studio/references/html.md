# Interactive HTML / Standalone BI Dashboard Reference

## 1. Delivery & CORS Rules (Critical)
- **Self-contained single HTML (default for Codex / offline sharing):** inline CSS/JS/SVG so the dashboard works offline with zero broken CDNs and can be shared as a single file.
- **Avoid `file://` CORS failures:** never rely on `fetch('summary.json')` when the user opens `index.html` directly via `file://` (browsers block it with CORS). Either:
  1. **Embed JSON inline** inside `<script type="application/json" id="dashboard-data">...</script>` during the build step (zero server needed), OR
  2. Serve via `python3 -m http.server` / lightweight API when fetching external JSON.
- **No PII in client payloads:** only embed aggregated mart numbers and non-PII dimensions.
- *(Antigravity inline widget note: external CDNs are blocked by CSP; use inline SVG/Canvas, semantic theme tokens `--foreground`/`--border`/`--chart-1..6`, and avoid `100vh`.)*

## 2. Anti-Slop Dashboard UX
- **Layout:** pick 1 pattern — `Metric Grid`, `Metric Table`, `Metric on Row` (sparkline + `Week / WoW / YoY / vs Plan`), or `Metric on Column`. Keep MVD `≤ 5` blocks; eliminate white-card borders around every widget (use unified background + whitespace proximity).
- **Navigation & Controls:** `Left → Top → Top` (sections left, filters top). Prefer **active filter-charts** (clickable horizontal bars with value + Δ% acting as chart + filter + legend) over dropdown stacks.
  - Control choice: multi-select short → Toggle chips, long → Checkbox; single-select page switch → Tabs; 2–5 short → Segmented Control; `>5` → Dropdown.
  - Put filters in the left sidebar **only** if mandatory before viewing; always include a `Reset Filters` button.
- **Header & Tooltips:** top-left title + data freshness timestamp (red if stale) + `ⓘ` metric definitions. Tooltips add context/formulas/click hints — never hide primary takeaways inside tooltips.
- **Client-side filtering math:** only aggregate **additive** fields (`SUM(sessions)` is NOT additive if cross-day; `SUM(deals_won)` and `SUM(won_revenue)` ARE additive). Recompute ratios as `SUM(num) / SUM(den)`, never `AVG(ratio)`.

## 3. Mandatory Render-View-Fix & Stress Test
- Verify at `1280px` desktop and `390px` mobile (single-column stack, trimmed table columns) via headless Playwright (screenshots + zero `console.error`/`pageerror`).
- Test worst-case values: long campaign names (60+ chars), `$0`, `-100%` delta, `12,345,678`, empty filter state. Verify contrast `≥4.5:1` text / `≥3:1` UI and zero clipped Cyrillic.
