# Macro inventory (static)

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
