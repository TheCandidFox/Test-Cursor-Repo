# Chewy Product Addition Form (PAF) Workbook Mapping

Experimental, auditable workflow for analyzing Chewy's macro-enabled Product Addition Form (`.xlsm`).

## Scope (current)

- Immutable source workbook under `inputs/source/`
- Primary entry sheet (user-confirmed): **Food & Treats**
- Map one product-entry row: titles, fields, dropdowns, validations, VBA/formula dependencies
- Produce branch catalogs, visual maps, and expected-valid sample workbooks for controlled upload testing

## Rules

- Never overwrite the source workbook
- Classify claims as OBSERVED / DERIVED / HYPOTHESIS / EXTERNALLY_VALIDATED / USER_CONFIRMED
- Do not upload to Chewy from this repository
- Macro execution only when explicitly authorized and technically available

See `CURSOR_CHEWY_AUTONOMOUS_HANDOFF.md` for the full contract.
