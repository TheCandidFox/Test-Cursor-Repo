# Chewy Product Addition Form (PAF) Workbook Mapping

Experimental, auditable workflow for analyzing Chewy's macro-enabled Product Addition Form (`.xlsm`).

## Current experiment scope

- Immutable source: `inputs/source/Blank_Chewy_PAF.xlsm`
- Entry sheet (user-confirmed): **Food & Treats**
- One-row field/dependency map + 39 Category Code branches
- Visual map: `reports/visual_field_dependency_map.txt` (JSON twin alongside)
- Samples package: `generated/packages/chewy_branch_samples_v01.zip`

## Resume / next session

Phases 0–5 are done on branch `cursor/chewy-workbook-mapping-fddf` (not `main`).  
See **`reports/checkpoints/NEXT_SESSION.md`** for Chewy upload steps and the Phase 6 resume prompt.

## Quick commands

```bash
python3 scripts/analyze_food_treats.py
python3 scripts/generate_food_treats_samples.py
python3 -m pytest tests/unit -q
```

## Rules

- Never overwrite the source workbook
- Claims classified OBSERVED / DERIVED / HYPOTHESIS / USER_CONFIRMED / EXTERNALLY_VALIDATED
- Do not upload to Chewy from this repository
- Samples are `expected-valid-workbook` until Chewy accepts them

See `CURSOR_CHEWY_AUTONOMOUS_HANDOFF.md` for the full contract.
