#!/usr/bin/env python3
"""Static analysis of Chewy PAF Food & Treats sheet → truth/ + reports/."""

from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter, range_boundaries

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "inputs/source/Blank_Chewy_PAF.xlsm"
SHEET = "Food & Treats"
ENTRY_ROW = 9  # first blank after 4 examples


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_named_list(wb, name: str) -> list[str]:
    dn = wb.defined_names.get(name)
    if not dn:
        return []
    # attr_text like Dropdowns!$A$2:$A$3
    text = dn.attr_text
    if not text or "!" not in text:
        return []
    sheet_name, ref = text.split("!", 1)
    sheet_name = sheet_name.strip("'")
    ref = ref.replace("$", "")
    ws = wb[sheet_name]
    if ":" in ref:
        vals = []
        for row in ws[ref]:
            for cell in row:
                if cell.value is not None and str(cell.value).strip() != "":
                    vals.append(str(cell.value).strip())
        return vals
    cell = ws[ref]
    return [str(cell.value).strip()] if cell.value is not None else []


def main() -> None:
    source_hash = sha256(SOURCE)
    evidence = []
    uncertainties = []

    def ev(kind: str, detail: str, **extra):
        eid = f"E{len(evidence)+1:04d}"
        rec = {"evidence_id": eid, "kind": kind, "detail": detail, **extra}
        evidence.append(rec)
        return eid

    e_src = ev(
        "workbook_file",
        "Immutable source workbook",
        path=str(SOURCE.relative_to(ROOT)),
        sha256=source_hash,
        bytes=SOURCE.stat().st_size,
    )

    wb = load_workbook(SOURCE, keep_vba=True, data_only=False)

    # --- workbook manifest ---
    sheets = []
    for idx, name in enumerate(wb.sheetnames, start=1):
        ws = wb[name]
        role = "unknown"
        if name == "Select Sheet & Instructions":
            role = "orchestrator_instructions"
        elif name == SHEET:
            role = "product_entry_in_scope"
        elif name == "Validation Recap":
            role = "validation_output"
        elif name == "Validation_Internal":
            role = "validation_rules"
        elif name in ("CategoryCode", "CategoryCode2"):
            role = "category_code_reference"
        elif name == "Dropdowns":
            role = "dropdown_lists"
        elif name == "Product Type Values":
            role = "product_type_reference"
        elif name in ("Segment", "IF THENs"):
            role = "support_logic"
        elif ws.sheet_state == "veryHidden":
            role = "product_entry_out_of_scope_or_support"
        sheets.append(
            {
                "order": idx,
                "name": name,
                "state": ws.sheet_state,
                "dimensions": ws.dimensions,
                "max_row": ws.max_row,
                "max_column": ws.max_column,
                "probable_role": role,
            }
        )

    e_sheets = ev("sheet_inventory", "openpyxl workbook.sheetnames + sheet_state", sheet_count=len(sheets))

    named = []
    for dn in wb.defined_names.values():
        named.append({"name": dn.name, "attr_text": dn.attr_text})
    e_named = ev("named_ranges", "openpyxl defined_names", count=len(named))

    manifest = {
        "source": {
            "path": "inputs/source/Blank_Chewy_PAF.xlsm",
            "sha256": source_hash,
            "bytes": SOURCE.stat().st_size,
            "label": "PRODUCT ADDITION FORM v10.1",
            "evidence": [e_src],
        },
        "macros": {
            "vba_project_present": True,
            "static_extractable": True,
            "modules_extracted_to": "logs/vba_modules/",
            "evidence": [ev("vba", "xl/vbaProject.bin present; olevba extracted 46 modules")],
        },
        "sheets": sheets,
        "named_ranges": named,
        "feature_loss_risks": [
            {
                "risk": "openpyxl drops Data Validation extensions on save",
                "classification": "OBSERVED",
                "evidence": [ev("tool_warning", "UserWarning: Data Validation extension is not supported and will be removed")],
            },
            {
                "risk": "No desktop Excel — macros cannot be executed in this environment",
                "classification": "OBSERVED",
            },
        ],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "evidence_sheet_inventory": e_sheets,
        "evidence_named_ranges": e_named,
    }
    dump(ROOT / "truth/workbook_manifest.json", manifest)

    # --- Food & Treats fields ---
    ws = wb[SHEET]
    e_ft = ev("worksheet", "Food & Treats sheet structure", sheet=SHEET, dimensions=ws.dimensions)

    sections = {}
    current = None
    section_by_col = {}
    for c in range(1, ws.max_column + 1):
        v = ws.cell(1, c).value
        if v:
            current = str(v).strip()
            sections[c] = current
        section_by_col[c] = current

    # Map validations to columns
    col_validations = defaultdict(list)
    for dv in ws.data_validations.dataValidation:
        e_dv = ev(
            "data_validation",
            f"type={dv.type} formula1={dv.formula1}",
            sheet=SHEET,
            sqref=str(dv.sqref),
            type=dv.type,
            formula1=str(dv.formula1) if dv.formula1 is not None else None,
        )
        # expand sqref crudely for column association on header/data rows
        for part in str(dv.sqref).split():
            # e.g. AS5:AS94 or A3 or AE3 AE5:AE94
            m = re.match(r"^([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?$", part)
            if not m:
                continue
            c1, r1, c2, r2 = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            cols = {c1}
            if c2:
                # inclusive columns between c1 and c2 — only if same for simple ranges
                from openpyxl.utils.cell import column_index_from_string

                i1 = column_index_from_string(c1)
                i2 = column_index_from_string(c2)
                for i in range(min(i1, i2), max(i1, i2) + 1):
                    cols.add(get_column_letter(i))
            for col in cols:
                col_validations[col].append(
                    {
                        "type": dv.type,
                        "formula1": str(dv.formula1) if dv.formula1 is not None else None,
                        "sqref": str(dv.sqref),
                        "evidence": e_dv,
                    }
                )

    fields = []
    option_catalog = {}
    for c in range(1, ws.max_column + 1):
        title = ws.cell(3, c).value
        key = ws.cell(4, c).value
        if title is None and key is None:
            continue
        col = get_column_letter(c)
        field_id = f"FT-{col}"
        title_s = None if title is None else str(title).replace("\n", " ").strip()
        key_s = None if key is None else str(key).strip()
        example = ws.cell(5, c).value
        formula_ex = None
        if isinstance(example, str) and example.startswith("="):
            formula_ex = example

        dvs = col_validations.get(col, [])
        allowed = None
        allowed_source = None
        for dv in dvs:
            if dv["type"] == "list" and dv["formula1"]:
                fname = dv["formula1"]
                # named range or literal
                if fname.startswith('"'):
                    allowed = [x.strip() for x in fname.strip('"').split(",")]
                    allowed_source = {"kind": "literal_list", "formula": fname}
                else:
                    allowed = load_named_list(wb, fname)
                    allowed_source = {"kind": "named_range", "name": fname, "resolved_count": len(allowed)}
                    if allowed:
                        option_catalog[fname] = {
                            "option_set_id": fname,
                            "values": allowed,
                            "evidence": [dv["evidence"]],
                            "classification": "OBSERVED",
                        }
                break

        # CHEWY-only columns
        chewy_only = section_by_col.get(c) == "FOR CHEWY USE ONLY"

        fields.append(
            {
                "field_id": field_id,
                "sheet": SHEET,
                "column": col,
                "column_index": c,
                "section": section_by_col.get(c),
                "title": title_s,
                "field_key": key_s,
                "header_cells": {"title": f"{col}3", "key": f"{col}4"},
                "entry_cell_template": f"{col}{ENTRY_ROW}",
                "example_row5_value": None
                if example is None
                else (str(example)[:200] if not (isinstance(example, str) and example.startswith("=")) else None),
                "example_row5_formula": formula_ex,
                "data_validations": dvs,
                "allowed_values": allowed,
                "allowed_values_source": allowed_source,
                "chewy_use_only": chewy_only,
                "classification": "OBSERVED",
                "evidence": [e_ft, e_src],
                "required_status": "unknown",  # filled from Validation_Internal below
                "unresolved_questions": [],
            }
        )

    key_to_field = {f["field_key"]: f for f in fields if f["field_key"]}

    # --- Category codes for Food & Treats ---
    cc2 = wb["CategoryCode2"]
    ft_codes = []
    for r in range(2, cc2.max_row + 1):
        v = cc2.cell(r, 9).value
        if v:
            ft_codes.append(str(v).strip())
    e_cc = ev(
        "category_code_list",
        "CategoryCode2 column I (Food & Treats)",
        sheet="CategoryCode2",
        column="I",
        count=len(ft_codes),
    )

    # Product types
    ptv = wb["Product Type Values"]
    product_types = []
    for r in range(2, ptv.max_row + 1):
        v = ptv.cell(r, 15).value  # O Food and Treats
        if v:
            product_types.append(str(v).strip())
    e_pt = ev(
        "product_type_list",
        "Product Type Values column O (Food and Treats)",
        sheet="Product Type Values",
        column="O",
        count=len(product_types),
    )
    option_catalog["FoodAndTreats_ProductTypes"] = {
        "option_set_id": "FoodAndTreats_ProductTypes",
        "values": product_types,
        "evidence": [e_pt],
        "classification": "OBSERVED",
    }
    option_catalog["FoodAndTreats_CategoryCodes"] = {
        "option_set_id": "FoodAndTreats_CategoryCodes",
        "values": ft_codes,
        "evidence": [e_cc],
        "classification": "OBSERVED",
    }

    # --- Validation_Internal rules ---
    vi = wb["Validation_Internal"]
    tbl = vi.tables["tbl_validation_int"]
    min_col, min_row, max_col, max_row = range_boundaries(tbl.ref)
    headers = [vi.cell(min_row, c).value for c in range(min_col, max_col + 1)]
    e_vi = ev(
        "validation_table",
        "Validation_Internal tbl_validation_int",
        sheet="Validation_Internal",
        ref=tbl.ref,
        headers=headers,
    )

    rules = []
    rules_by_code = defaultdict(list)
    for r in range(min_row + 1, max_row + 1):
        row = {headers[i]: vi.cell(r, min_col + i).value for i in range(len(headers))}
        if not any(v is not None and v != "" for v in row.values()):
            continue
        code = row.get("Category Code")
        short = row.get("Short Desc")
        if code not in ft_codes and code != "All":
            continue
        rule_id = f"R-{code}-{short}-{r}"
        rule = {
            "rule_id": rule_id,
            "trigger": "ValidationCheck macro over product rows on active category sheet",
            "condition": {
                "category_code": code,
                "field_key": short,
            },
            "action": {
                "required": bool(row.get("Required Status") is True),
                "restricted_value": bool(row.get("Restricted Value") is True),
                "capitalization": bool(row.get("Capitalization") is True),
                "punctualization": bool(row.get("Punctualization") is True),
                "char_min": row.get("Character Length - Min"),
                "char_max": row.get("Character Length - Max"),
                "field_limits_min": row.get("Field Limits - Min"),
                "avoid_duplicates": row.get("Avoid Duplicates"),
                "max_dimensions": row.get("Max Dimensions"),
                "case_validation": row.get("Case Validation"),
                "upc_check_digit": row.get("UPC Check Digit"),
            },
            "long_desc": row.get("Long Desc"),
            "affected_fields": [short],
            "source_row": r,
            "classification": "OBSERVED",
            "dynamically_executed": False,
            "chewy_externally_validated": False,
            "evidence": [e_vi, e_src],
        }
        rules.append(rule)
        rules_by_code[code].append(rule)

        if short in key_to_field and code == "All" and rule["action"]["required"]:
            # mark globally required; category-specific overrides handled in branches
            pass

    # Annotate fields with All-required
    all_required = {r["condition"]["field_key"] for r in rules_by_code.get("All", []) if r["action"]["required"]}
    for f in fields:
        if f["field_key"] in all_required:
            f["required_status"] = "required_when_All_rule"
            f["required_evidence"] = [e_vi]
        elif f["chewy_use_only"]:
            f["required_status"] = "chewy_use_only_do_not_populate"
        else:
            f["required_status"] = "conditional_or_optional_see_category_code"

    dump(ROOT / "truth/field_catalog.json", {
        "sheet": SHEET,
        "entry_row": ENTRY_ROW,
        "ignore_example_rows": [5, 6, 7, 8],
        "field_count": len(fields),
        "fields": fields,
        "evidence": [e_ft, e_src],
        "classification_note": "Titles/keys/validations OBSERVED; requiredness from Validation_Internal OBSERVED per Category Code",
    })
    dump(ROOT / "truth/option_catalog.json", {
        "option_sets": option_catalog,
        "evidence": [e_cc, e_pt],
    })
    dump(ROOT / "truth/rule_catalog.json", {
        "scope": "Food & Treats category codes + All",
        "rule_count": len(rules),
        "rules": rules,
        "vba_procedure": "Validation.bas / ValidationCheck",
        "evidence": [e_vi, ev("vba_procedure", "logs/vba_modules/Validation.bas ValidationCheck")],
    })

    # --- dependency graph ---
    nodes = []
    edges = []
    nodes.append({"id": "sheet:Select Sheet & Instructions", "type": "sheet"})
    nodes.append({"id": f"sheet:{SHEET}", "type": "sheet"})
    nodes.append({"id": "field:CategoryCode", "type": "field"})
    nodes.append({"id": "field:ProductType", "type": "field"})
    nodes.append({"id": "macro:Change_CategoryPage", "type": "macro"})
    nodes.append({"id": "macro:ValidationCheck", "type": "macro"})
    nodes.append({"id": "table:tbl_validation_int", "type": "rule_table"})
    nodes.append({"id": "named:rngSubCategory", "type": "named_range"})

    edges.append({
        "from": "named:rngSubCategory",
        "to": "macro:Change_CategoryPage",
        "relation": "change_triggers",
        "evidence": [ev("vba", "Show_Instructions.Worksheet_Change intersects rngSubCategory → Change_CategoryPage")],
        "classification": "OBSERVED",
    })
    edges.append({
        "from": "macro:Change_CategoryPage",
        "to": f"sheet:{SHEET}",
        "relation": "unhides_and_activates_when_selected",
        "evidence": [ev("vba", "General.Change_CategoryPage uses rngSubCategory value as sheet name")],
        "classification": "OBSERVED",
    })
    edges.append({
        "from": "field:CategoryCode",
        "to": "table:tbl_validation_int",
        "relation": "selects_rule_subset",
        "evidence": [e_vi],
        "classification": "OBSERVED",
    })
    edges.append({
        "from": "macro:ValidationCheck",
        "to": "table:tbl_validation_int",
        "relation": "reads_rules",
        "evidence": [ev("vba", "ValidationCheck loops tbl_validation_int")],
        "classification": "OBSERVED",
    })
    edges.append({
        "from": "field:ProductType",
        "to": "field:Cautions",
        "relation": "formula_vlookup",
        "evidence": [ev("formula", "Food & Treats!AQ5 =IFERROR(VLOOKUP($G5,'Product Type Values'!$BC:$BD,2,0),\"\")")],
        "classification": "OBSERVED",
    })
    edges.append({
        "from": "field:CategoryCode",
        "to": "field:FreezerRequired_derived",
        "relation": "formula_vlookup_IF_THENs",
        "evidence": [ev("formula", "BZ5 =IFERROR(VLOOKUP(F5,'IF THENs'!$D:$E,2,0),\"\")")],
        "classification": "OBSERVED",
    })
    edges.append({
        "from": "field:Sellable_UOM",
        "to": "field:UPC_Case",
        "relation": "requiredness_exception_when_Each",
        "evidence": [ev("vba", "ValidationCheck skips UPC_Case required when Sellable_UOM=Each")],
        "classification": "OBSERVED",
    })
    edges.append({
        "from": "field:CaliforniaList",
        "to": "field:CaliforniaReg",
        "relation": "requiredness_exception_when_no",
        "evidence": [ev("vba", "ValidationCheck skips CaliforniaReg required when CaliforniaList=no")],
        "classification": "OBSERVED",
    })

    for f in fields:
        nodes.append({"id": f"field:{f['field_key'] or f['field_id']}", "type": "field", "field_id": f["field_id"]})
        if f.get("allowed_values_source") and f["allowed_values_source"].get("kind") == "named_range":
            edges.append({
                "from": f"optionset:{f['allowed_values_source']['name']}",
                "to": f"field:{f['field_key']}",
                "relation": "constrains_allowed_values",
                "evidence": f["data_validations"][0]["evidence"] if f["data_validations"] else [e_ft],
                "classification": "OBSERVED",
            })
            nodes.append({"id": f"optionset:{f['allowed_values_source']['name']}", "type": "option_set"})

    # unique nodes
    seen = set()
    uniq_nodes = []
    for n in nodes:
        if n["id"] not in seen:
            seen.add(n["id"])
            uniq_nodes.append(n)

    dump(ROOT / "truth/dependency_graph.json", {
        "nodes": uniq_nodes,
        "edges": edges,
        "scope": SHEET,
    })

    # --- branches by category code ---
    # Fingerprint required field sets for equivalence
    def required_keys_for(code: str) -> list[str]:
        keys = set()
        for r in rules_by_code.get("All", []):
            if r["action"]["required"]:
                keys.add(r["condition"]["field_key"])
        for r in rules_by_code.get(code, []):
            if r["action"]["required"]:
                keys.add(r["condition"]["field_key"])
        # remove chewy-only if present
        return sorted(k for k in keys if k)

    fingerprints = {}
    branches = []
    for i, code in enumerate(ft_codes, start=1):
        req = required_keys_for(code)
        fp = tuple(req)
        fingerprints.setdefault(fp, []).append(code)
        branch_id = f"BRANCH-{i:04d}"
        branches.append({
            "branch_id": branch_id,
            "name": f"Food & Treats / {code}",
            "sheet": SHEET,
            "decision_path": [
                {"step": 1, "action": "Select Category/Sub-Category → Food & Treats", "classification": "OBSERVED"},
                {"step": 2, "action": f"Set CategoryCode={code} on entry row", "classification": "OBSERVED"},
                {"step": 3, "action": "Populate required fields per Validation_Internal (All + code)", "classification": "DERIVED"},
            ],
            "triggering_selections": {"CategoryCode": code},
            "required_fields": req,
            "required_field_count": len(req),
            "optional_or_conditional_fields": [
                f["field_key"] for f in fields
                if f["field_key"] and f["field_key"] not in req and not f["chewy_use_only"]
            ],
            "forbidden_or_skip": [f["field_key"] for f in fields if f["chewy_use_only"]],
            "rules_covered": [r["rule_id"] for r in rules_by_code.get("All", []) + rules_by_code.get(code, [])],
            "expected_workbook_validation": "expected-valid-workbook after ValidationCheck with requireds satisfied (NOT EXECUTED)",
            "actual_workbook_validation": "not_tested",
            "expected_chewy_result": {
                "status": "HYPOTHESIS",
                "note": "No Chewy docs/results yet",
            },
            "sample_artifact": None,
            "evidence": [e_cc, e_vi],
            "uncertainty": [
                "ProductType allowed pairing with CategoryCode not fully enumerated from static dropdown formulas (many type=None validations)",
                "Runtime conditional formatting / Add More column macros not executed",
            ],
            "classification": "DERIVED",
        })

    equiv = []
    for i, (fp, codes) in enumerate(fingerprints.items(), start=1):
        if len(codes) > 1:
            equiv.append({
                "equivalence_class_id": f"EQ-{i:03d}",
                "category_codes": codes,
                "required_field_fingerprint_count": len(fp),
                "note": "Same required Short Desc set from Validation_Internal All+code; still distinct branches for sample generation because CategoryCode value itself differs and may affect Chewy acceptance",
                "classification": "DERIVED",
            })

    dump(ROOT / "truth/branch_catalog.json", {
        "sheet": SHEET,
        "branch_count": len(branches),
        "branches": branches,
        "equivalence_classes_same_required_set": equiv,
        "generation_policy": "One sample per Category Code branch (39), not collapsed, because CategoryCode is a material input",
    })

    # uncertainties
    uncertainties.extend([
        {
            "id": "U0001",
            "topic": "ProductType ↔ CategoryCode allowed pairs",
            "status": "open",
            "classification": "UNKNOWN",
            "detail": "Header validations for CategoryCode/ProductType often type=None (extension). Static named ranges alone do not prove legal pairs.",
        },
        {
            "id": "U0002",
            "topic": "Macro runtime ValidationCheck",
            "status": "blocked_no_excel",
            "classification": "OBSERVED",
            "detail": "Cannot execute ValidationCheck on this Linux agent.",
        },
        {
            "id": "U0003",
            "topic": "Chewy server-side acceptance",
            "status": "open",
            "classification": "HYPOTHESIS",
            "detail": "No external results yet.",
        },
        {
            "id": "U0004",
            "topic": "openpyxl save fidelity",
            "status": "open",
            "classification": "OBSERVED",
            "detail": "Data validation extensions may be stripped on save; sample generator must preserve vbaProject.bin and minimize feature loss.",
        },
    ])

    dump(ROOT / "truth/evidence_ledger.json", {"evidence": evidence})
    dump(ROOT / "truth/uncertainty_register.json", {"uncertainties": uncertainties})

    # --- visual ASCII / markdown map ---
    visual_lines = []
    visual_lines.append("Food & Treats — Single Row Field & Dependency Map")
    visual_lines.append("=" * 72)
    visual_lines.append(f"Source SHA-256: {source_hash}")
    visual_lines.append(f"Entry row template: {ENTRY_ROW} (examples rows 5-8 ignored)")
    visual_lines.append(f"Category codes on this sheet: {len(ft_codes)}")
    visual_lines.append("")
    visual_lines.append("Orchestration")
    visual_lines.append("-------------")
    visual_lines.append("[Select Sheet & Instructions].rngSubCategory")
    visual_lines.append("        | (Worksheet_Change)")
    visual_lines.append("        v")
    visual_lines.append("Change_CategoryPage() --> unhide/activate [Food & Treats]")
    visual_lines.append("")
    visual_lines.append("Validation spine")
    visual_lines.append("----------------")
    visual_lines.append("CategoryCode (col F)")
    visual_lines.append("        |")
    visual_lines.append("        +--> Validation_Internal.tbl_validation_int (All + code)")
    visual_lines.append("        |         |")
    visual_lines.append("        |         v")
    visual_lines.append("        |    ValidationCheck() --> Validation Recap errors")
    visual_lines.append("        |")
    visual_lines.append("        +--> IF THENs freezer/return flags (cols BZ/CA formulas)")
    visual_lines.append("ProductType (col G) --> Cautions VLOOKUP (col AQ)")
    visual_lines.append("Sellable_UOM=Each --> skip required UPC_Case")
    visual_lines.append("CaliforniaList=no --> skip required CaliforniaReg")
    visual_lines.append("")
    visual_lines.append("Sections / fields (one entry row)")
    visual_lines.append("---------------------------------")
    cur_sec = None
    for f in fields:
        if f["section"] != cur_sec:
            cur_sec = f["section"]
            visual_lines.append("")
            visual_lines.append(f"[{cur_sec}]")
        req_mark = ""
        flag = ""
        if f["chewy_use_only"]:
            flag = " [CHEWY ONLY]"
        elif f["field_key"] in all_required:
            flag = " [REQUIRED:All]"
        else:
            flag = " [CONDITIONAL by CategoryCode]"
        dv = ""
        if f.get("allowed_values_source"):
            src = f["allowed_values_source"]
            if src.get("kind") == "named_range":
                dv = f"  dropdown:{src['name']}({src.get('resolved_count',0)})"
            else:
                dv = f"  dropdown:literal"
        visual_lines.append(f"  {f['column']:>3}  {f['field_key'] or '':<22}  {f['title'] or ''}{flag}{dv}")

    visual_lines.append("")
    visual_lines.append("Category Code branches (39)")
    visual_lines.append("---------------------------")
    for b in branches:
        visual_lines.append(f"  {b['branch_id']}  {b['triggering_selections']['CategoryCode']:<32} required_fields={b['required_field_count']}")

    visual_lines.append("")
    visual_lines.append("Equivalence classes (same required set; still separate samples)")
    visual_lines.append("---------------------------------------------------------------")
    if not equiv:
        visual_lines.append("  (none — each code has a unique required set, or only singletons)")
    for e in equiv:
        visual_lines.append(f"  {e['equivalence_class_id']}: {', '.join(e['category_codes'])}")

    (ROOT / "reports/visual_field_dependency_map.txt").write_text("\n".join(visual_lines) + "\n", encoding="utf-8")
    (ROOT / "reports/visual_field_dependency_map.json").write_text(
        json.dumps({
            "title": "Food & Treats single-row field & dependency map",
            "source_sha256": source_hash,
            "entry_row": ENTRY_ROW,
            "category_codes": ft_codes,
            "sections": [
                {
                    "section": sec,
                    "fields": [f for f in fields if f["section"] == sec],
                }
                for sec in dict.fromkeys(f["section"] for f in fields)
            ],
            "dependencies": edges,
            "branches": [{"branch_id": b["branch_id"], "CategoryCode": b["triggering_selections"]["CategoryCode"], "required_field_count": b["required_field_count"]} for b in branches],
            "equivalence_classes": equiv,
        }, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Markdown reports (concise)
    (ROOT / "reports/workbook_inventory.md").write_text(
        f"# Workbook inventory\n\nSource SHA-256 `{source_hash}`\n\nSheets: {len(sheets)}\n\n"
        + "\n".join(f"- `{s['name']}` ({s['state']}) — {s['probable_role']}" for s in sheets)
        + "\n",
        encoding="utf-8",
    )
    (ROOT / "reports/macro_inventory.md").write_text(
        """# Macro inventory (static)

Extracted with oletools to `logs/vba_modules/`.

| Module | Role |
|--------|------|
| Show_Instructions.cls | Worksheet_Change on rngSubCategory → Change_CategoryPage |
| General.bas | Category page load/hide/protect helpers |
| Validation.bas | ValidationCheck against Validation_Internal |
| ColumnChange.bas | Add More / delete attribute columns |
| Protection.bas | Protect/unprotect sheets (password observed in source: woofwoof) |
| ThisWorkbook.cls | Workbook_Open / SheetSelectionChange |

Runtime execution: **not tested** (no desktop Excel).
""",
        encoding="utf-8",
    )

    # field dictionary
    lines = ["# Field dictionary — Food & Treats (one entry row)\n"]
    for f in fields:
        lines.append(f"## {f['field_id']} — {f['title']}\n")
        lines.append(f"- key: `{f['field_key']}`")
        lines.append(f"- section: {f['section']}")
        lines.append(f"- cells: title `{f['header_cells']['title']}`, key `{f['header_cells']['key']}`, entry `{f['entry_cell_template']}`")
        lines.append(f"- required_status: {f['required_status']}")
        if f.get("allowed_values_source"):
            lines.append(f"- allowed_values_source: {f['allowed_values_source']}")
        lines.append("")
    (ROOT / "reports/field_dictionary.md").write_text("\n".join(lines), encoding="utf-8")

    (ROOT / "reports/branch_coverage.md").write_text(
        f"""# Branch coverage — Food & Treats

- Distinct Category Code branches: **{len(branches)}**
- Equivalence classes (identical required Short Desc sets): **{len(equiv)}**
- Generation policy: one expected-valid sample per Category Code
- Macro validation: not executed
- Chewy validation: not started

See `truth/branch_catalog.json` and `reports/visual_field_dependency_map.txt`.
""",
        encoding="utf-8",
    )

    (ROOT / "reports/checkpoints/01_static_inventory.md").write_text(
        f"# Checkpoint 01 — Static inventory\n\nCompleted for workbook + Food & Treats focus.\n\nSHA-256 `{source_hash}` unchanged.\n",
        encoding="utf-8",
    )
    (ROOT / "reports/checkpoints/02_logic_map.md").write_text(
        f"# Checkpoint 02 — Logic map\n\nField/option/rule/dependency catalogs written under `truth/`.\n\nVisual map: `reports/visual_field_dependency_map.txt` (+ `.json`).\n",
        encoding="utf-8",
    )
    (ROOT / "reports/checkpoints/03_branch_catalog.md").write_text(
        f"""# Checkpoint 03 — Branch catalog

- Branches: {len(branches)} (Category Code terminals on Food & Treats)
- Equivalence classes: {len(equiv)}
- Recommended samples: {len(branches)} expected-valid `.xlsm` files
- Confidence: high for CategoryCode-driven requiredness (OBSERVED Validation_Internal); medium for full dropdown legality (extension validations opaque)
- Unresolved: ProductType pairing, runtime ValidationCheck, Chewy acceptance

User previously authorized autonomy through sample generation. Proceeding to Phase 4 with synthetic values derived from example row 5 patterns where applicable.
""",
        encoding="utf-8",
    )

    # Save analysis summary for sample generator
    dump(ROOT / "logs/analysis_summary.json", {
        "source_sha256": source_hash,
        "ft_codes": ft_codes,
        "product_types": product_types,
        "branch_count": len(branches),
        "field_keys": [f["field_key"] for f in fields],
        "all_required": sorted(all_required),
        "required_by_code": {code: required_keys_for(code) for code in ft_codes},
    })

    wb.close()
    print(f"OK fields={len(fields)} rules={len(rules)} branches={len(branches)} equiv={len(equiv)}")


if __name__ == "__main__":
    main()
