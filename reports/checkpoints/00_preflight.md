# Checkpoint 00 — Preflight

**Date:** 2026-08-16  
**Classification legend:** OBSERVED / DERIVED / HYPOTHESIS / USER_CONFIRMED / EXTERNALLY_VALIDATED

## Source workbook

| Item | Value | Class |
|------|-------|-------|
| Candidate file | `Blank_Chewy_PAF_b14f.xlsm` (upload) → copied to `inputs/source/Blank_Chewy_PAF.xlsm` | OBSERVED |
| Size | 2,193,360 bytes | OBSERVED |
| SHA-256 | `ab8b66d31203b582650403cff87e052f0d1776dc024369301ea98af106831dd4` | OBSERVED |
| Copy identical to upload | yes (`cmp`) | OBSERVED |
| Title string | PRODUCT ADDITION FORM v10.1 | OBSERVED |
| Allowed in Git | yes | USER_CONFIRMED |

## Repository / branch status

| Item | Value |
|------|-------|
| Base | `main` (clean before bootstrap) |
| Bootstrap | Contract, directory skeleton, config, source copy, README, `.gitignore` |
| Analysis branch | `cursor/chewy-workbook-mapping-fddf` (cloud naming; contract alias `experiment/chewy-workbook-mapping` recorded only) |

## Environment

| Item | Value | Class |
|------|-------|-------|
| OS | Linux 6.12.94+ x86_64 | OBSERVED |
| Python | 3.12.3 | OBSERVED |
| openpyxl | 3.1.5 | OBSERVED |
| oletools / olevba | 0.60.2 — static VBA extract OK | OBSERVED |
| Desktop Excel | **not available** | OBSERVED |
| LibreOffice | **not available** | OBSERVED |
| Macro permission | allowed by user | USER_CONFIRMED |
| Macro execution possible here | **no** (no Excel COM / desktop Excel) | DERIVED |

## Workbook sheets (41) — probable roles

| Sheet | Visibility | Probable role | Class |
|-------|------------|---------------|-------|
| Select Sheet & Instructions | visible | Orchestrator: Category/Sub-Category selection; instructions | OBSERVED |
| Food & Treats | visible | **Product-entry sheet for this experiment** | USER_CONFIRMED + OBSERVED |
| Validation Recap | visible | Validation error output table | OBSERVED (VBA `ValidationCheck`) |
| Validation_Internal | veryHidden | Required/restricted field rules by Category Code | OBSERVED |
| CategoryCode / CategoryCode2 | veryHidden | Category code hierarchies / per-sheet code lists | OBSERVED |
| Dropdowns | veryHidden | Named-range dropdown value lists | OBSERVED |
| Product Type Values | veryHidden | Product-type lists + VLOOKUP support (e.g. Cautions) | OBSERVED |
| Segment / IF THENs | veryHidden | Segment mapping / Prop65 & freezer flags | OBSERVED |
| Other category sheets (Pet Bird, Toys, …) | veryHidden | Alternate product-entry sheets (out of scope) | OBSERVED |

## Probable product-entry sheet

**`Food & Treats`** — confidence: **high**

Evidence:

1. USER_CONFIRMED as the map target.
2. Currently visible category sheet with four example product rows (rows 5–8); user instructed to ignore examples and map **one entry row** from titles/fields/dropdowns.
3. Instructions text: select Category & Sub-Category to navigate to a specific sheet; macros required for that navigation (`Show_Instructions.Worksheet_Change` → `Change_CategoryPage`).
4. `CategoryCode2` column I header = `Food & Treats` with **39** category codes (OBSERVED).

## VBA inspectability

| Item | Value |
|------|-------|
| `xl/vbaProject.bin` | present, 199,680 bytes |
| Password-protected VBA project | not detected by olevba extract |
| Modules extracted | 46 streams (General, Validation, ColumnChange, Protection, ThisWorkbook, sheet classes) |
| Key procedures | `Change_CategoryPage`, `LoadCategory`, `ValidationCheck`, `ColumnChange_Add/Delete`, protect/unprotect helpers |

## Preservation risks / blockers

1. **openpyxl warning:** “Data Validation extension is not supported and will be removed” — saving via openpyxl may drop advanced validation features. Mitigation: prefer byte-copy + surgical XML cell edits for sample generation; verify `vbaProject.bin` hash after any save.
2. **No desktop Excel** — cannot execute macros or reproduce Excel calculation/UI validation runtime on this agent.
3. **Chewy acceptance unknown** — no external docs/results yet (USER_CONFIRMED). Samples are `expected-valid-workbook` only.
4. Some CategoryCode sheet labels (e.g. `m-dog-dental-hard-chews`) differ from Validation_Internal / CategoryCode2 codes (e.g. `m-dog-dental-treats`, `m-dog-hard-chews`) — do not assume synonymy without evidence.

## Branch-map complexity (Food & Treats only)

| Metric | Estimate | Class |
|--------|----------|-------|
| Fields on entry row (cols with titles/keys) | ~81 | OBSERVED |
| Data validations on sheet | 72 | OBSERVED |
| Category codes for this sheet (`CategoryCode2!I`) | 39 | OBSERVED |
| Validation_Internal rules (workbook-wide) | 2605 rows / 339 category codes + `All` | OBSERVED |
| Distinct terminal branches (first cut) | **≈39** by Category Code (required-field sets differ); further split if Product Type / Food vs Treats changes requiredness beyond code | DERIVED |
| Example rows | 4 (ignore for mapping) | USER_CONFIRMED |

## User answers incorporated

1. Sole source: blank PAF — yes.  
2. Git: workbook may be committed.  
3. Branch naming: use `cursor/...-fddf`.  
4. Entry model: Food & Treats; one row map; ignore last three examples (map from titles; use at most one example as illustration).  
5. Scope: full Food & Treats field/dependency map; generate workbooks mirroring branches.  
6. Macros: permitted; blocked here by missing Excel.  
7. No Chewy docs yet.  
8. Prefer autonomy; preflight then continue as far as evidence allows.

## Blocking questions remaining

**None for Phase 0–3 static work on Food & Treats.**

Deferred (non-blocking for static map):

- Real product values vs synthetic placeholders for samples.  
- Whether to generate all 39 category-code samples or a reduced equivalence-class set after comparing required-field fingerprints.

## Recommended next action (post-preflight autonomy plan)

Given your preference for maximum autonomy and the lack of Excel here:

| Wave | Phases | Action |
|------|--------|--------|
| **A (now)** | 1–3 | Static inventory, field/rule/dependency catalogs, visual map, branch catalog for Food & Treats; stop only if ambiguity blocks sample specs |
| **B (same run if stable)** | 4–5 | Generate one `.xlsm` per evidence-supported Category Code branch via macro-preserving copy technique; package ZIP; **no Chewy upload** |
| **C (later / other branch)** | 6 | Ingest Chewy upload results when you provide them |

**Do not consolidate past Phase 5** without external results. Macro runtime tests remain blocked until a Windows+Excel environment is available.
