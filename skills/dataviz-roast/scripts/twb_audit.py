#!/usr/bin/env python3
"""Token-safe Tableau .twb inspector and deterministic batch patcher.

Never loads raw multi-MB XML into an LLM context: emits a compact JSON audit
digest (~300-1500 tokens) and applies safe AST-level batch fixes.
Refuses .twbx files by default to avoid touching embedded data/extracts.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

DEFAULT_SHEET_RE = re.compile(r"^(Sheet|Лист)\s*\d+$", re.IGNORECASE)
DUAL_AXIS_SHELF_RE = re.compile(r"\]\s*\+\s*\[")
AVG_RATIO_RE = re.compile(
    r"\bAVG\s*\([^)]*(rate|cvr|ratio|pct|percent|roas|ctr|margin|conversion)",
    re.IGNORECASE,
)
RAW_TABLE_RE = re.compile(r"(^|[.`])(events_|events_intraday_|raw_)", re.IGNORECASE)
MART_TABLE_RE = re.compile(r"(^|[.`])(v_)?mart_", re.IGNORECASE)

# Preserve Tableau XML namespace prefixes on write
TABLEAU_NAMESPACES = {
    "user": "http://www.tableausoftware.com/xml/user",
}


def _register_namespaces(path: Path) -> None:
    for prefix, uri in TABLEAU_NAMESPACES.items():
        ET.register_namespace(prefix, uri)
    try:
        for _, (prefix, uri) in ET.iterparse(path, events=("start-ns",)):
            if prefix:
                ET.register_namespace(prefix, uri)
    except ET.ParseError:
        pass


def _check_twb(path: Path) -> None:
    if not path.exists():
        sys.exit(f"ERROR: file not found: {path}")
    if path.suffix.lower() != ".twb":
        sys.exit("ERROR: only plain .twb (XML without data) is supported; do not pass .twbx.")


def _has_dual_axis(ws: ET.Element) -> bool:
    for tag in ("rows", "cols"):
        el = ws.find(f".//{tag}")
        if el is not None and el.text and DUAL_AXIS_SHELF_RE.search(el.text):
            return True
    y_axes = {p.get("y-axis-name") for p in ws.findall(".//panes/pane") if p.get("y-axis-name")}
    x_axes = {p.get("x-axis-name") for p in ws.findall(".//panes/pane") if p.get("x-axis-name")}
    return len(y_axes) > 1 or len(x_axes) > 1


def _is_multiselect_filter(zone: ET.Element) -> bool:
    mode = (zone.get("mode") or "").lower()
    if mode in {"checkdropdown", "checklist"}:
        return True
    if mode in {"dropdown", "radiolist", "slider", "typein", "compact"}:
        return False
    return zone.get("type-v2") == "filter" or zone.get("type") == "filter"


def cmd_summary(path: Path) -> dict:
    _check_twb(path)
    tree = ET.parse(path)
    root = tree.getroot()

    worksheets = root.findall(".//worksheets/worksheet")
    dashboards = root.findall(".//dashboards/dashboard")
    datasources = [d for d in root.findall(".//datasources/datasource") if d.get("name") != "Parameters"]

    default_named_sheets = []
    dual_axis_sheets = []
    custom_sql_count = len(root.findall(".//relation[@type='text']"))
    calc_count = 0
    uncommented_long_calcs = []
    avg_of_ratio_calcs = []
    non_mart_tables: set[str] = set()
    raw_tables: set[str] = set()
    fonts_used: set[str] = set()
    filters_without_apply = 0
    total_quick_filters = 0
    ds_summaries = []

    for ds in datasources:
        conns = ds.findall(".//connection")
        conn_classes = sorted({c.get("class") for c in conns if c.get("class") and c.get("class") != "federated"})
        has_embedded_username = any(bool((c.get("username") or "").strip()) for c in conns)
        extract_el = ds.find("extract")
        is_extract = extract_el is not None and extract_el.get("enabled", "true").lower() == "true"

        tables = []
        for rel in ds.findall(".//relation[@type='table']"):
            tbl = (rel.get("table") or rel.get("name") or "").strip("[]`")
            if tbl:
                tables.append(tbl)
                if RAW_TABLE_RE.search(tbl):
                    raw_tables.add(tbl)
                if not MART_TABLE_RE.search(tbl):
                    non_mart_tables.add(tbl)

        ds_summaries.append({
            "name": ds.get("caption") or ds.get("name"),
            "classes": conn_classes,
            "mode": "extract" if is_extract else "live",
            "has_embedded_username": has_embedded_username,
            "tables": sorted(set(tables))[:20],
        })

        for col in ds.findall("column"):
            calc = col.find("calculation")
            if calc is not None and calc.get("formula"):
                calc_count += 1
                formula = calc.get("formula", "")
                label = col.get("caption") or col.get("name")
                if len(formula) > 120 and "//" not in formula and "/*" not in formula:
                    uncommented_long_calcs.append(label)
                if AVG_RATIO_RE.search(formula):
                    avg_of_ratio_calcs.append(label)

    ws_summaries = []
    for ws in worksheets:
        name = ws.get("name", "")
        if DEFAULT_SHEET_RE.match(name):
            default_named_sheets.append(name)
        if _has_dual_axis(ws):
            dual_axis_sheets.append(name)
        for style in ws.findall(".//format[@attr='font-family']"):
            if style.get("value"):
                fonts_used.add(style.get("value"))
        for run in ws.findall(".//run[@fontname]"):
            if run.get("fontname"):
                fonts_used.add(run.get("fontname"))
        ws_summaries.append({
            "name": name,
            "filters": len(ws.findall(".//filter")),
            "has_custom_tooltip": ws.find(".//customized-tooltip") is not None,
        })

    db_summaries = []
    for db in dashboards:
        zones = db.findall(".//zone")
        qfilters = [
            z for z in zones
            if z.get("type-v2") == "filter"
            or z.get("type") == "filter"
            or (z.get("mode") or "").lower() in {"checkdropdown", "checklist", "dropdown", "radiolist", "slider"}
        ]
        total_quick_filters += len(qfilters)
        for qf in qfilters:
            if _is_multiselect_filter(qf) and qf.get("show-apply") != "true":
                filters_without_apply += 1
        db_summaries.append({
            "name": db.get("name", ""),
            "zones": len(zones),
            "quick_filters": len(qfilters),
        })

    return {
        "file": str(path),
        "size_kb": round(path.stat().st_size / 1024, 1),
        "tableau_version": root.get("version"),
        "counts": {
            "datasources": len(datasources),
            "worksheets": len(worksheets),
            "dashboards": len(dashboards),
            "calculated_fields": calc_count,
            "custom_sql_relations": custom_sql_count,
            "quick_filters": total_quick_filters,
        },
        "hygiene_flags": {
            "default_named_sheets": default_named_sheets,
            "dual_axis_sheets": dual_axis_sheets,
            "raw_or_events_tables": sorted(raw_tables),
            "non_mart_tables": sorted(non_mart_tables),
            "avg_of_ratio_calcs": avg_of_ratio_calcs[:15],
            "multiselect_filters_without_apply": filters_without_apply,
            "uncommented_long_calcs": uncommented_long_calcs[:15],
            "fonts_used": sorted(fonts_used),
        },
        "datasources": ds_summaries,
        "dashboards": db_summaries,
        "worksheets": ws_summaries[:40],
    }


def cmd_patch(path: Path, out: Path, enable_apply: bool, font: str | None) -> dict:
    _check_twb(path)
    if path.resolve() == out.resolve():
        bak = path.with_suffix(path.suffix + ".bak")
        shutil.copy2(path, bak)
    _register_namespaces(path)
    tree = ET.parse(path)
    root = tree.getroot()
    changes = {"apply_enabled": 0, "format_fonts_updated": 0, "run_fonts_updated": 0}

    if enable_apply:
        for z in root.findall(".//dashboards/dashboard//zone"):
            if _is_multiselect_filter(z) and z.get("show-apply") != "true":
                z.set("show-apply", "true")
                changes["apply_enabled"] += 1

    if font:
        for fmt in root.findall(".//format[@attr='font-family']"):
            if fmt.get("value") != font:
                fmt.set("value", font)
                changes["format_fonts_updated"] += 1
        for run in root.findall(".//run[@fontname]"):
            if run.get("fontname") != font:
                run.set("fontname", font)
                changes["run_fonts_updated"] += 1

    tree.write(out, encoding="utf-8", xml_declaration=True)
    # Verify written XML re-parses cleanly
    ET.parse(out)
    return {"written": str(out), "xml_valid": True, "changes": changes}


def main() -> None:
    p = argparse.ArgumentParser(description="Token-safe Tableau .twb auditor & batch patcher")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("summary", help="Print compact JSON audit digest")
    s.add_argument("twb", type=Path)

    pt = sub.add_parser("patch", help="Apply deterministic XML hygiene fixes")
    pt.add_argument("twb", type=Path)
    pt.add_argument("--out", type=Path, required=True)
    pt.add_argument("--enable-apply", action="store_true", help="Enable Apply button on multi-select dashboard filters")
    pt.add_argument("--font", type=str, default=None, help="Standardize font-family and <run fontname> attributes")

    args = p.parse_args()
    if args.cmd == "summary":
        print(json.dumps(cmd_summary(args.twb), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(cmd_patch(args.twb, args.out, args.enable_apply, args.font), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
