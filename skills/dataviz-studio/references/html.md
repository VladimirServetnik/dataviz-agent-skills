# HTML dashboards

## Delivery

Test the actual delivery mode. For `file://`, embed aggregate non-PII JSON. Use HTTP/API for external JSON. Bundle assets for offline or CSP-restricted delivery. Test offline with networking disabled: `file://` can still load a CDN. Keep filters near the top, show their state and reset, label freshness and incomplete periods, and re-aggregate only additive metrics. Compute ratios from summed numerators and denominators.

## Recurring KPI profile

Start from the approved artifact and update its generator. Use restrained typography and separators, zero-based bars for discrete periods, direct labels where legible, and equal-height charts side by side. Omit background gridlines unless they aid reading. When ranking, sort descending by the selected metric and key colour by category ID across changes. Apply specified brightness once, independently of opacity. Preserve the approved responsive grid and usable mobile tables.

For fact versus plan, make actual prominent, place the plan alongside it in smaller grey type, and show attainment with a compact progress bar. Show run rate in absolute terms and as a share of plan only when computable. Use the project's formulas, thresholds and approved styles.

## One smoke report

- On the final artifact, use Playwright at 1280 and 390 px in each required delivery mode. Save initial and exercised screenshots, assert zero console/page errors, and inspect for visible warnings, clipped labels (including Cyrillic), contrast (4.5:1 text, 3:1 UI) and layout. Check iframe height and initialized charts if embedded. When Playwright is unavailable, report the gap and give the manual opening command for the actual delivery mode.
- Check controls change selected state **and** expected content. Exercise relevant long labels, zero/large values, extreme deltas and empty selections. Check colour on an observed rank change; otherwise record the coverage gap.
- Reuse the project's smoke script when available. Record artifact hash, delivery mode, viewports, states, gaps and evidence links. A pass covers only the browser checks recorded for that exact combination. Rerun affected checks after edits and fill uncovered states or modes.
- Review screenshots separately. Unresolved visible defects or warnings affecting the task block visual sign-off even with a passing smoke run. Source reconciliation, Roast's decision audit and Tableau checks still require their own evidence.
