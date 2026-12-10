#!/usr/bin/env python3
"""Declarative JSON-spec -> validated Tableau .twb compiler.

Reduces LLM token spend 5-10x by compiling a compact ~60-line dashboard_spec.json
into a clean, structurally valid Tableau .twb XML workbook with:
- Automatic <datasource-dependencies> & <column-instance> generation
- Automatic 0..100000 zone geometry from declarative row/col grid
- Clean white background (#FFFFFF), unified sans-serif font, top header filters
  with show-apply="true", and optional active Dashboard Filter Actions
- Built-in L1 structural & anti-slop validation (MVD <= 5 sheets, no Sheet 1,
  no dual-axis, no overlapping zones)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom

DEFAULT_SHEET_RE = re.compile(r"^(Sheet|Лист)\s*\d+$", re.IGNORECASE)
SHELF_TOKEN_RE = re.compile(r"\[([a-z0-9_]+):([^:\]]+):([a-z]+)\]", re.IGNORECASE)
PLAIN_COL_RE = re.compile(r"^\[([^\]:]+)\]$")


def _uid(prefix: str) -> str:
    return f"{prefix}.{uuid.uuid4().hex[:16]}"


def _extract_field_refs(expr: str) -> list[tuple[str | None, str, str | None]]:
    """Return list of (derivation, field_name, suffix) found in a shelf/encoding string."""
    if not expr:
        return []
    found = [(m.group(1), m.group(2), m.group(3)) for m in SHELF_TOKEN_RE.finditer(expr)]
    if found:
        return found
    m = PLAIN_COL_RE.match(expr.strip())
    if m:
        return [(None, m.group(1), None)]
    return []


def _qualify_shelf(ds_id: str, expr: str) -> str:
    if not expr or not expr.strip():
        return ""
    tokens = []
    for part in expr.split():
        if part.startswith(f"[{ds_id}]."):
            tokens.append(part)
        elif part.startswith("["):
            tokens.append(f"[{ds_id}].{part}")
        else:
            tokens.append(part)
    return " ".join(tokens)


def _build_datasource(spec_ds: dict, calc_fields: list[dict], version: str) -> tuple[ET.Element, str, dict[str, dict]]:
    ds_id = _uid("federated")
    ds = ET.Element("datasource", {
        "caption": spec_ds["name"],
        "inline": "true",
        "name": ds_id,
        "version": version,
    })

    ds_type = spec_ds.get("type", "excel").lower()
    conn_id = _uid(ds_type)

    if ds_type == "excel":
        nc = ET.SubElement(ds, "named-connection", {"caption": spec_ds["name"], "name": conn_id})
        ET.SubElement(nc, "connection", {
            "class": "excel-direct",
            "cleaning": "no",
            "compat": "no",
            "filename": spec_ds["filepath"],
            "validate": "no",
        })
        sheet = spec_ds.get("sheet_name", "Sheet1")
        rel = ET.SubElement(ds, "relation", {
            "connection": conn_id,
            "name": sheet,
            "table": f"[{sheet}$]",
            "type": "table",
        })
    elif ds_type == "csv":
        filepath = Path(spec_ds["filepath"])
        nc = ET.SubElement(ds, "named-connection", {"caption": spec_ds["name"], "name": conn_id})
        ET.SubElement(nc, "connection", {
            "class": "textscan",
            "directory": str(filepath.parent),
            "filename": filepath.name,
            "separator": spec_ds.get("separator", ","),
        })
        rel = ET.SubElement(ds, "relation", {
            "connection": conn_id,
            "name": filepath.name,
            "table": f"[{filepath.stem}#csv]",
            "type": "table",
        })
    elif ds_type == "sqlproxy":
        ET.SubElement(ds, "connection", {
            "class": "sqlproxy",
            "dbname": spec_ds["dbname"],
            "server": spec_ds["server"],
            "channel": spec_ds.get("channel", "https"),
            "port": str(spec_ds.get("port", 443)),
        })
        rel = None
    else:  # database (postgres, databricks, sqlserver, etc.)
        conn_attrs = {
            "class": spec_ds.get("connection_class", ds_type),
            "server": spec_ds["server"],
            "dbname": spec_ds["database"],
        }
        for opt in ("schema", "port", "username"):
            if spec_ds.get(opt):
                conn_attrs[opt] = str(spec_ds[opt])
        conn = ET.SubElement(ds, "connection", conn_attrs)
        rel = None
        for tbl in spec_ds.get("tables", []):
            rel = ET.SubElement(conn, "relation", {
                "name": tbl["name"],
                "table": tbl["table"],
                "type": "table",
            })

    col_meta: dict[str, dict] = {}
    columns = spec_ds.get("columns", [])
    if rel is not None and columns:
        cols_el = ET.SubElement(rel, "columns", {"header": "yes", "outcome": "6"})
        for idx, c in enumerate(columns):
            ET.SubElement(cols_el, "column", {
                "datatype": c.get("datatype", "string"),
                "name": c["name"],
                "ordinal": str(idx),
            })

    for c in columns:
        role = c.get("role", "measure" if c.get("datatype") in {"real", "integer"} else "dimension")
        ctype = "quantitative" if role == "measure" else "nominal"
        col_meta[c["name"]] = {"name": f"[{c['name']}]", "datatype": c.get("datatype", "string"), "role": role, "type": ctype}
        ET.SubElement(ds, "column", {
            "caption": c["name"],
            "datatype": c.get("datatype", "string"),
            "name": f"[{c['name']}]",
            "role": role,
            "type": ctype,
        })

    for cf in calc_fields:
        calc_id = f"Calculation_{uuid.uuid4().hex[:12]}"
        role = cf.get("role", "measure")
        ctype = "quantitative" if role == "measure" else "nominal"
        attrs = {
            "caption": cf["caption"],
            "datatype": cf.get("datatype", "real"),
            "name": f"[{calc_id}]",
            "role": role,
            "type": ctype,
        }
        if cf.get("default_format"):
            attrs["default-format"] = cf["default_format"]
        col_el = ET.SubElement(ds, "column", attrs)
        ET.SubElement(col_el, "calculation", {"class": "tableau", "formula": cf["formula"]})
        col_meta[cf["caption"]] = {"name": f"[{calc_id}]", "datatype": attrs["datatype"], "role": role, "type": ctype}

    ET.SubElement(ds, "aliases", {"enabled": "yes"})
    return ds, ds_id, col_meta


def _build_worksheet(ws_spec: dict, ds_id: str, col_meta: dict[str, dict], font: str, global_filters: list[dict]) -> ET.Element:
    ws = ET.Element("worksheet", {"name": ws_spec["name"]})
    table = ET.SubElement(ws, "table")
    view = ET.SubElement(table, "view")

    dss = ET.SubElement(view, "datasources")
    ET.SubElement(dss, "datasource", {"name": ds_id})

    # Collect all field references for <datasource-dependencies>
    refs: list[tuple[str | None, str, str | None]] = []
    for key in ("rows", "cols", "color", "size", "label"):
        refs.extend(_extract_field_refs(ws_spec.get(key, "")))
    all_filters = list(global_filters) + list(ws_spec.get("filters", []))
    for f in all_filters:
        refs.extend(_extract_field_refs(f["column"]))

    deps = ET.SubElement(view, "datasource-dependencies", {"datasource": ds_id})
    seen_cols: set[str] = set()
    seen_inst: set[str] = set()
    for deriv, fname, suffix in refs:
        meta = col_meta.get(fname, {"name": f"[{fname}]", "datatype": "string", "role": "dimension", "type": "nominal"})
        if meta["name"] not in seen_cols:
            seen_cols.add(meta["name"])
            ET.SubElement(deps, "column", {
                "datatype": meta["datatype"],
                "name": meta["name"],
                "role": meta["role"],
                "type": meta["type"],
            })
        if deriv and suffix:
            inst_name = f"[{deriv}:{fname}:{suffix}]"
            if inst_name not in seen_inst:
                seen_inst.add(inst_name)
                ET.SubElement(deps, "column-instance", {
                    "column": meta["name"],
                    "derivation": deriv.upper() if deriv in {"sum", "avg", "min", "max", "cnt"} else "None",
                    "name": inst_name,
                    "pivot": "key",
                    "type": "quantitative" if suffix.startswith("q") else "nominal",
                })

    for f in all_filters:
        ET.SubElement(view, "filter", {
            "class": f.get("class", "categorical"),
            "column": _qualify_shelf(ds_id, f["column"]),
        })

    rows_el = ET.SubElement(view, "rows")
    rows_el.text = _qualify_shelf(ds_id, ws_spec.get("rows", ""))
    cols_el = ET.SubElement(view, "cols")
    cols_el.text = _qualify_shelf(ds_id, ws_spec.get("cols", ""))

    # Clean BI style (unified font, no clutter)
    style = ET.SubElement(table, "style")
    sr_all = ET.SubElement(style, "style-rule", {"element": "all"})
    ET.SubElement(sr_all, "format", {"attr": "font-family", "value": font})
    sr_mark = ET.SubElement(style, "style-rule", {"element": "mark"})
    ET.SubElement(sr_mark, "mark", {"class": ws_spec.get("mark_type", "Bar")})

    panes = ET.SubElement(table, "panes")
    pane = ET.SubElement(panes, "pane")
    ET.SubElement(pane, "mark", {"class": ws_spec.get("mark_type", "Bar")})
    if any(ws_spec.get(k) for k in ("color", "size", "label")):
        enc = ET.SubElement(pane, "encodings")
        if ws_spec.get("color"):
            ET.SubElement(enc, "color", {"column": _qualify_shelf(ds_id, ws_spec["color"])})
        if ws_spec.get("size"):
            ET.SubElement(enc, "size", {"column": _qualify_shelf(ds_id, ws_spec["size"])})
        if ws_spec.get("label"):
            ET.SubElement(enc, "text", {"column": _qualify_shelf(ds_id, ws_spec["label"])})

    return ws


def _compute_zones(worksheets: list[dict], global_filters: list[dict], ds_id: str, title: str, subtitle: str) -> list[dict]:
    """Deterministically compute non-overlapping 0..100000 coordinates from row/col grid."""
    header_h = 11000
    body_h = 100000 - header_h
    zones: list[dict] = []

    # Top header: title left (65%), global filters right (35%)
    title_w = 65000 if global_filters else 100000
    zones.append({"type": "text", "x": 0, "y": 0, "w": title_w, "h": header_h, "text": f"{title}\n{subtitle}".strip()})
    if global_filters:
        fw = (100000 - title_w) // len(global_filters)
        for idx, gf in enumerate(global_filters):
            fx = title_w + idx * fw
            w = (100000 - fx) if idx == len(global_filters) - 1 else fw
            zones.append({
                "type": "filter",
                "x": fx,
                "y": 0,
                "w": w,
                "h": header_h,
                "column": _qualify_shelf(ds_id, gf["column"]),
                "mode": gf.get("mode", "checkdropdown"),
                "show_apply": gf.get("show_apply", True),
            })

    # Group worksheets by row
    rows_map: dict[int, list[dict]] = {}
    for ws in worksheets:
        r = ws.get("grid", {}).get("row", 0)
        rows_map.setdefault(r, []).append(ws)

    sorted_rows = sorted(rows_map.keys())
    row_weights = [max(w.get("grid", {}).get("row_weight", 1) for w in rows_map[r]) for r in sorted_rows]
    total_weight = sum(row_weights) or 1

    cur_y = header_h
    for idx_r, (r, wt) in enumerate(zip(sorted_rows, row_weights)):
        rh = (100000 - cur_y) if idx_r == len(sorted_rows) - 1 else int(body_h * wt / total_weight)
        items = sorted(rows_map[r], key=lambda w: w.get("grid", {}).get("col", 0))
        total_span = sum(w.get("grid", {}).get("col_span", 1) for w in items) or 1
        cur_x = 0
        for idx_c, ws in enumerate(items):
            span = ws.get("grid", {}).get("col_span", 1)
            cw = (100000 - cur_x) if idx_c == len(items) - 1 else int(100000 * span / total_span)
            zones.append({"type": "worksheet", "name": ws["name"], "x": cur_x, "y": cur_y, "w": cw, "h": rh})
            cur_x += cw
        cur_y += rh

    return zones


def validate_spec(spec: dict, allow_over_mvd: bool = False) -> list[str]:
    errors: list[str] = []
    worksheets = spec.get("worksheets", [])
    if not worksheets:
        errors.append("Spec must define at least 1 worksheet.")
    if not allow_over_mvd and len(worksheets) > 5:
        errors.append(f"MVD rule violated: {len(worksheets)} worksheets > 5 (pass --allow-over-mvd to override).")
    if len(spec.get("global_filters", [])) > 5:
        errors.append("Too many global header filters (>5); replace with active filter-charts.")
    for ws in worksheets:
        if DEFAULT_SHEET_RE.match(ws.get("name", "")):
            errors.append(f"Default worksheet name banned: '{ws['name']}'.")
        if ws.get("dual_axis"):
            errors.append(f"Dual axis banned on '{ws['name']}'; stack aligned charts instead.")
    return errors


def build_twb(spec: dict, allow_over_mvd: bool = False) -> tuple[str, dict]:
    errors = validate_spec(spec, allow_over_mvd=allow_over_mvd)
    if errors:
        raise ValueError("Spec validation failed:\n- " + "\n- ".join(errors))

    meta = spec["meta"]
    version = str(meta.get("tableau_version", "2024.2"))
    font = meta.get("font", "Inter")
    bg = meta.get("background", "#FFFFFF")

    root = ET.Element("workbook", {
        "source-platform": meta.get("platform", "win"),
        "version": version,
        "xmlns:user": "http://www.tableausoftware.com/xml/user",
    })

    prefs = ET.SubElement(root, "preferences")
    ET.SubElement(prefs, "preference", {"name": "ui.encoding.shelf.height", "value": "250"})

    dss = ET.SubElement(root, "datasources")
    ds_el, ds_id, col_meta = _build_datasource(spec["datasource"], spec.get("calculated_fields", []), version)
    dss.append(ds_el)

    global_filters = spec.get("global_filters", [])
    ws_container = ET.SubElement(root, "worksheets")
    for ws_spec in spec["worksheets"]:
        ws_container.append(_build_worksheet(ws_spec, ds_id, col_meta, font, global_filters))

    dbs = ET.SubElement(root, "dashboards")
    db = ET.SubElement(dbs, "dashboard", {"name": meta.get("dashboard_name", "Overview")})
    db_style = ET.SubElement(db, "style")
    sr_db = ET.SubElement(db_style, "style-rule", {"element": "dash-background"})
    ET.SubElement(sr_db, "format", {"attr": "background-color", "value": bg})
    ET.SubElement(db, "size", {"maxwidth": str(meta.get("width", 1366)), "maxheight": str(meta.get("height", 820))})

    zones_el = ET.SubElement(db, "zones")
    root_zone = ET.SubElement(zones_el, "zone", {
        "id": "1", "type": "layout-basic", "x": "0", "y": "0", "w": "100000", "h": "100000",
    })

    computed = _compute_zones(spec["worksheets"], global_filters, ds_id, meta.get("title", ""), meta.get("subtitle", ""))
    for idx, z in enumerate(computed, start=2):
        attrs = {"id": str(idx), "x": str(z["x"]), "y": str(z["y"]), "w": str(z["w"]), "h": str(z["h"])}
        if z["type"] == "worksheet":
            attrs.update({"type": "worksheet", "name": z["name"]})
            ET.SubElement(root_zone, "zone", attrs)
        elif z["type"] == "filter":
            attrs.update({
                "type-v2": "filter",
                "mode": z["mode"],
                "param": z["column"],
                "show-apply": "true" if z["show_apply"] else "false",
            })
            ET.SubElement(root_zone, "zone", attrs)
        else:
            attrs.update({"type": "text"})
            z_el = ET.SubElement(root_zone, "zone", attrs)
            ft = ET.SubElement(z_el, "formatted-text")
            run = ET.SubElement(ft, "run", {"fontname": font})
            run.text = z["text"]

    if spec.get("active_filter_actions") and len(spec["worksheets"]) > 1:
        actions = ET.SubElement(root, "actions")
        act = ET.SubElement(actions, "action", {
            "caption": "Active Filter Action",
            "name": "[Action1]",
        })
        ET.SubElement(act, "activation", {"auto-clear": "true", "type": "on-select"})
        ET.SubElement(act, "source", {"dashboard": meta.get("dashboard_name", "Overview"), "type": "sheet"})
        ET.SubElement(act, "command", {"command": "tsc:brush"})

    raw_xml = ET.tostring(root, encoding="unicode")
    # Structural L1 self-check
    parsed = ET.fromstring(raw_xml)
    ws_names = {w.get("name") for w in parsed.findall(".//worksheets/worksheet")}
    for wz in parsed.findall(".//dashboards/dashboard//zone[@type='worksheet']"):
        if wz.get("name") not in ws_names:
            raise RuntimeError(f"Broken dashboard zone reference: {wz.get('name')}")

    dom = minidom.parseString(raw_xml)
    pretty = '<?xml version="1.0" encoding="utf-8"?>\n' + dom.toprettyxml(indent="  ").split("\n", 1)[1]
    report = {
        "dashboard": meta.get("dashboard_name", "Overview"),
        "worksheets": len(ws_names),
        "zones": len(computed),
        "global_filters": len(global_filters),
        "active_filter_actions": bool(spec.get("active_filter_actions")),
        "validated": True,
    }
    return pretty, report


def main() -> None:
    p = argparse.ArgumentParser(description="Compile declarative dashboard_spec.json to Tableau .twb")
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="Compile spec JSON to .twb and run L1 validation")
    b.add_argument("spec", type=Path)
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--allow-over-mvd", action="store_true")

    v = sub.add_parser("validate", help="Validate spec JSON without writing .twb")
    v.add_argument("spec", type=Path)
    v.add_argument("--allow-over-mvd", action="store_true")

    args = p.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))

    if args.cmd == "validate":
        errs = validate_spec(spec, allow_over_mvd=args.allow_over_mvd)
        if errs:
            print(json.dumps({"valid": False, "errors": errs}, ensure_ascii=False, indent=2))
            sys.exit(1)
        print(json.dumps({"valid": True, "worksheets": len(spec.get("worksheets", []))}, ensure_ascii=False, indent=2))
        return

    xml_text, report = build_twb(spec, allow_over_mvd=args.allow_over_mvd)
    args.out.write_text(xml_text, encoding="utf-8")
    report["output"] = str(args.out)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
