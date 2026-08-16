# Next session — resume after Chewy access

**Stop point:** Phases 0–5 complete. Phase 6 blocked until manual Chewy uploads.

**Do not look at `main` for samples.** Use this branch / PR:

- Branch: `cursor/chewy-workbook-mapping-fddf`
- PR: https://github.com/TheCandidFox/Test-Cursor-Repo/pull/1
- Zip: `generated/packages/chewy_branch_samples_v01.zip`  
  Direct: https://github.com/TheCandidFox/Test-Cursor-Repo/raw/cursor/chewy-workbook-mapping-fddf/generated/packages/chewy_branch_samples_v01.zip

## What is already saved in Git

| Artifact | Path |
|----------|------|
| Source workbook (immutable) | `inputs/source/Blank_Chewy_PAF.xlsm` |
| Config + decisions | `config/project_config.yaml` |
| Field/rule/branch truth | `truth/*.json` |
| Visual map | `reports/visual_field_dependency_map.txt` |
| Sample package (39 workbooks) | `generated/packages/chewy_branch_samples_v01.zip` |
| Per-sample manifests | `generated/manifests/` |
| Phase checkpoints | `reports/checkpoints/00`–`05`, `AUTONOMY_RECOMMENDATION.md` |
| Contract | `CURSOR_CHEWY_AUTONOMOUS_HANDOFF.md` |

Working tree was clean when this note was written; no extra local save is required.

## What you do on the Chewy computer

1. Download the zip from the branch/PR (not from `main`).
2. Optionally spot-check 2–3 `.xlsm` files in Excel with macros; run ValidationCheck.
3. Upload a **starter set** first (not all 39 required on day one), e.g. dry food, wet food, treats, toppings, fresh/frozen, one cat + one dog.
4. Capture for each upload:
   - `branch_id` / filename
   - accept vs reject
   - full error text/codes if rejected
   - date/time
5. Return results by either:
   - dropping files into `inputs/chewy_results/`, or
   - filling `upload_tracking.csv` from the zip, or
   - pasting a few early failures into chat

## Suggested prompt to resume Phase 6

> Chewy results are in [chat / `inputs/chewy_results/` / updated `upload_tracking.csv`]. Create `cursor/chewy-error-feedback-fddf` from the current mapping branch, ingest the results, update branch/external-validation status, and recommend which samples to regenerate or which additional branches to add.

## Explicitly not done yet

- Desktop Excel ValidationCheck execution
- Any Chewy upload (manual only)
- Phase 6 reconciliation / expanding beyond the 39 Category Code branches based on server errors
