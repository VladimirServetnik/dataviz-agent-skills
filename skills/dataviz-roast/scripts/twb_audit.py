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
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

DEFAULT_SHEET_RE = re.compile(r"^(Sheet|Лист)\s*\d+$", re.IGNORECASE)


def _check_twb(path: Path) -> None:
    if not path.exists():
        sys.exit(f"ERROR: file not found: {path}")
    if path.suffix.lower() != ".twb":
        sys.exit("ERROR: only plain .twb (XML without data) is supported; do not pass .twbx.")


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
    fonts_used: set[str] = set()
    filters_without_apply = 0
    total_quick_filters = 0

    for ds in datasources:
        for col in ds.findall("column"):
            calc = col.find("calculation")
            if calc is not None and calc.get("formula"):
                calc_count += 1
                formula = calc.get("formula", "")
                if len(formula) > 120 and "//" not in formula and "/*" not in formula:
                    uncommented_long_calcs.append(col.get("caption") or col.get("name"))

    ws_summaries = []
    for ws in worksheets:
        name = ws.get("name", "")
        if DEFAULT_SHEET_RE.match(name):
            default_named_sheets.append(name)
        if ws.find(".//dual-axis") is not None or "dual" in ET.tostring(ws, encoding="unicode").lower():
            if ws.find(".//dual-axis") is not None:
                dual_axis_sheets.append(name)
        for style in ws.findall(".//format[@attr='font-family']"):
            val = style.get("value")
            if val:
                fonts_used.add(val)
        ws_summaries.append({
            "name": name,
            "filters": len(ws.findall(".//filter")),
            "has_custom_tooltip": ws.find(".//customized-tooltip") is not None,
        })

    db_summaries = []
    for db in dashboards:
        zones = db.findall(".//zone")
        qfilters = [z for z in zones if z.get("type-v2") == "filter" or z.get("mode") in {"checkdropdown", "dropdown", "list", "slider"}]
        total_quick_filters += len(qfilters)
        for qf in qfilters:
            if qf.get("show-apply") != "true":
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
            "filters_without_apply_button": filters_without_apply,
            "uncommented_long_calcs": uncommented_long_calcs[:15],
            "fonts_used": sorted(fonts_used),
        },
        "dashboards": db_summaries,
        "worksheets": ws_summaries[:40],
    }


def cmd_patch(path: Path, out: Path, enable_apply: bool, font: str | None) -> dict:
    _check_twb(path)
    tree = ET.parse(path)
    root = tree.getroot()
    changes = {"apply_enabled": 0, "fonts_updated": 0}

    if enable_apply:
        for z in root.findall(".//dashboards/dashboard//zone"):
            if z.get("type-v2") == "filter" or z.get("mode") in {"checkdropdown", "dropdown", "list"}:
                if z.get("show-apply") != "true":
                    z.set("show-apply", "true")
                    changes["apply_enabled"] += 1

    if font:
        for fmt in root.findall(".//format[@attr='font-family']"):
            if fmt.get("value") != font:
                fmt.set("value", font)
                changes["fonts_updated"] += 1

    tree.write(out, encoding="utf-8", xml_declaration=True)
    return {"written": str(out), "changes": changes}


def main() -> None:
    p = argparse.ArgumentParser(description="Token-safe Tableau .twb auditor & batch patcher")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("summary", help="Print compact JSON audit digest")
    s.add_argument("twb", type=Path)

    pt = sub.add_parser("patch", help="Apply deterministic XML hygiene fixes")
    pt.add_argument("twb", type=Path)
    pt.add_argument("--out", type=Path, required=True)
    pt.add_argument("--enable-apply", action="store_true", help="Enable Apply button on dashboard quick filters")
    pt.add_argument("--font", type=str, default=None, help="Standardize font-family attributes")

    args = p.parse_args()
    if args.cmd == "summary":
        print(json.dumps(cmd_summary(args.twb), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(cmd_patch(args.twb, args.out, args.enable_apply, args.font), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
