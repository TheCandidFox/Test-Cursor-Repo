# Cursor Autonomous Handoff: Chewy Product Addition Workbook Analysis

## 0. How Cursor Must Use This File

This Markdown file is both the setup instruction and the project contract. The user should need to provide Cursor only:

1. this Markdown file; and
2. one macro-enabled Chewy Excel workbook (`.xlsm`).

Cursor must perform the repository setup, safely locate the supplied workbook, create the working structure, inspect the environment, and conduct the phased analysis described below. The user is not expected to rename the workbook, manually create directories, edit configuration placeholders, or know the entry-sheet name before the preflight.

### 0.1 Bootstrap responsibilities

When first instructed to follow this file, Cursor must:

1. Read this entire file before changing anything.
2. Inspect the current repository and Git status without destroying or overwriting existing work.
3. Locate the supplied `.xlsm` file in the workspace/repository. If exactly one is present, treat it as the candidate source workbook. If zero or more than one are present, stop and ask the user which file is the source.
4. Determine whether the workbook may be committed to GitHub. Until the user explicitly confirms that it may, add its location to `.gitignore` and keep it local.
5. If the repository has no meaningful project files yet, place this contract at the repository root, create the directory skeleton in Section 5, and make a conservative initial project commit on `main` only if committing is available and safe.
6. Create or switch to `experiment/chewy-workbook-mapping` before analytical implementation or generated artifacts. Never discard unrelated changes to force the branch operation.
7. Copy the candidate workbook into `inputs/source/` without modifying the original attachment or download. Record hashes of both and confirm the copies are identical.
8. Automatically inventory the workbook's sheets and identify the probable product-entry sheet using evidence. Do not guess if the choice is ambiguous.
9. Complete Phase 0 and return one consolidated preflight response using the format below.

### 0.2 First response protocol

Cursor's first response must contain:

- source workbook found, location, file size, and SHA-256;
- current repository/branch status and what setup actions were completed;
- workbook sheets discovered and evidence-supported probable roles;
- probable product-entry sheet and confidence;
- whether VBA can be inspected;
- whether desktop Excel and safe macro execution are available;
- identified preservation risks or blockers;
- estimated branch-map complexity if it can be responsibly estimated;
- one consolidated numbered list of questions that actually block the next phase;
- the precise next action Cursor recommends.

Do not ask questions that can be answered by inspecting the workbook or environment. Group all material clarification questions into this single response instead of interrupting repeatedly.

If there are no blocking questions and the entry sheet is supported by high-confidence evidence, Cursor may proceed through static Phases 1–3. It must still stop for user review at the Phase 3 branch-catalog checkpoint before mass-generating workbook samples or executing macros.

### 0.3 Minimal send-off prompt

The user should be able to start the project with only this prompt:

> Read the supplied Markdown contract completely, inspect the supplied Chewy macro-enabled Excel workbook, and follow the contract. Begin safely, perform all work you can support with evidence, and return the required consolidated preflight report and any blocking questions. Do not overwrite the source workbook, guess at ambiguous workbook meaning, execute macros without permission, or upload anything to Chewy.

## 1. Purpose

This repository is an experimental, auditable workflow for analyzing a macro-enabled Excel workbook used for Chewy product additions.

The immediate objective is to:

1. Inspect the workbook without altering the source file.
2. Identify the intended product-entry worksheet and distinguish it from supporting or output worksheets.
3. Map fields, dropdowns, formulas, validations, named ranges, VBA macros, and dependencies.
4. Identify every distinct, evidence-supported valid terminal branch for entering one product.
5. Produce one populated `.xlsm` sample per known-valid terminal branch when technically possible.
6. Package the samples, manifests, evidence, and reports into a ZIP suitable for controlled Chewy upload testing.
7. Later ingest Chewy validation/error reports and reconcile external results with the workbook-derived rules.

This project must separate three different questions:

- **Workbook mechanics:** What the workbook and its macros require or allow.
- **Chewy acceptance:** What Chewy's external system actually accepts.
- **Merchandising recommendations:** Which truthful attributes or filters are strategically useful for a given product.

Evidence from one layer must not be presented as proof of another.

## 2. Non-Negotiable Rules

### 2.1 Preserve the source

- Treat the uploaded workbook as immutable evidence.
- Never save changes over the original workbook.
- Calculate and record a SHA-256 hash before analysis.
- Copy the workbook into a working directory before any manipulation.
- Preserve VBA, formatting, hidden sheets, named ranges, data validation, formulas, comments, notes, external links, and workbook metadata unless a documented test explicitly requires a change.
- Never strip macros by casually loading and saving an `.xlsm` through a library that cannot preserve all workbook features.

### 2.2 Do not guess

Every material claim must be classified as one of:

- `OBSERVED`: directly present in the workbook, VBA, formula, validation rule, note, or supplied Chewy documentation.
- `DERIVED`: logically computed from observed evidence; the derivation must be recorded.
- `HYPOTHESIS`: plausible but not proven; never treat it as a rule.
- `EXTERNALLY_VALIDATED`: confirmed by a Chewy upload result or authoritative Chewy documentation.
- `USER_CONFIRMED`: explicitly supplied or approved by the user.

If the intended entry sheet, meaning of a field, validity of a branch, or recommended product attribute cannot be established, mark it `UNKNOWN` and request clarification. Do not silently select the most likely answer.

### 2.3 Evidence is mandatory

Each workbook rule, field interpretation, dependency edge, and branch must cite evidence as specifically as possible, for example:

- workbook filename and SHA-256;
- worksheet and cell/range;
- named range;
- formula text;
- data-validation formula or list source;
- VBA module, procedure, and relevant line range;
- comment, note, instruction, or supplied external document;
- Chewy result file and error row/code.

### 2.4 Control scope

- Analyze one product-entry workflow first.
- Do not attempt a Cartesian product of every dropdown value unless evidence shows every combination is meaningful.
- A **distinct branch** exists when a selection changes at least one of: required fields, allowed values, visible/active fields, validation behavior, macro path, generated output, or expected Chewy acceptance.
- Equivalent combinations that traverse the same rules may be grouped into an equivalence class, but all grouping logic must be documented.
- Generate at least one sample for every evidence-supported valid terminal branch, not merely every high-level category.

## 3. Configuration Cursor Must Derive or Request

Cursor must create `config/project_config.yaml` during Phase 0. It must derive safe facts from the workbook and environment before asking the user.

```yaml
source_workbook: "AUTO-DETECT THE SINGLE SUPPLIED XLSM"
source_sha256: "CALCULATE"
intended_product_entry_sheet: "DERIVE FROM EVIDENCE OR ASK ONCE IF AMBIGUOUS"
product_or_category_for_first_test: "ASK BEFORE SAMPLE GENERATION IF NOT EVIDENT"
macro_execution_allowed: false
excel_desktop_available_on_test_machine: "DETECT"
chewy_uploads_are_manual: true
source_workbook_allowed_in_git: false
```

Defaults are deliberately conservative:

- Macro execution is prohibited until the user explicitly approves it after the preflight.
- Chewy submission is always manual unless separately and explicitly authorized.
- The workbook must remain uncommitted unless the user confirms it may be stored in GitHub.
- Synthetic product values may be proposed but not inserted until their provenance and purpose are documented.

If the product-entry sheet cannot be identified with high confidence, show the candidate sheets and evidence in the consolidated preflight response and ask the user to select one. Do not populate anything before resolution.

## 4. Git and Branch Strategy

Cursor is responsible for applying this branch strategy. Do not conduct the experiment directly on `main` after the initial project skeleton is committed.

Recommended sequence:

1. Commit the project brief and empty directory structure to `main`.
2. Create `experiment/chewy-workbook-mapping` for static inspection, schemas, dependency mapping, and sample generation.
3. Tag the accepted pre-upload baseline, for example `chewy-preupload-baseline-v1`.
4. After Chewy results are available, create `experiment/chewy-error-feedback` from the accepted baseline.
5. Merge only reviewed, reproducible tooling and documentation back into `main`.

Never commit secrets, API keys, customer-confidential data, or unredacted sensitive product information. Confirm whether the workbook is permitted in GitHub before committing it; otherwise keep it in a gitignored local input directory.

## 5. Proposed Repository Layout

```text
/
|-- CURSOR_CHEWY_AUTONOMOUS_HANDOFF.md
|-- README.md
|-- .gitignore
|-- config/
|   `-- project_config.example.yaml
|-- inputs/
|   |-- source/                 # immutable local originals; normally gitignored
|   |-- chewy_docs/             # supplied authoritative documentation
|   `-- chewy_results/          # later external result/error files
|-- schemas/
|   |-- workbook_manifest.schema.json
|   |-- field_catalog.schema.json
|   |-- rule_catalog.schema.json
|   |-- dependency_graph.schema.json
|   |-- branch_catalog.schema.json
|   |-- sample_manifest.schema.json
|   `-- external_result.schema.json
|-- truth/
|   |-- workbook_manifest.json
|   |-- field_catalog.json
|   |-- option_catalog.json
|   |-- rule_catalog.json
|   |-- dependency_graph.json
|   |-- branch_catalog.json
|   |-- evidence_ledger.json
|   `-- uncertainty_register.json
|-- scripts/
|-- tests/
|   |-- fixtures/
|   |-- unit/
|   `-- integration/
|-- reports/
|   |-- checkpoints/
|   |-- workbook_inventory.md
|   |-- macro_inventory.md
|   |-- field_dictionary.md
|   |-- branch_coverage.md
|   `-- discrepancies.md
|-- generated/
|   |-- samples/
|   |-- manifests/
|   `-- packages/
`-- logs/
```

Generated artifacts and confidential inputs should be gitignored unless the user explicitly approves committing them.

## 6. Canonical Roots of Truth

JSON files under `truth/` are the machine-readable roots of truth. Reports and generated samples must be derived from them. Do not let narrative Markdown become the only record of a rule.

### 6.1 `workbook_manifest.json`

Record:

- source filename, size, timestamp, and SHA-256;
- file type and macro presence;
- worksheet names, order, visibility, protection, used ranges, and probable roles;
- tables, named ranges, external links, connections, queries, and calculation settings;
- detected feature-loss risks associated with the selected libraries or operating environment.

### 6.2 `field_catalog.json`

Each field should include, where observable:

- stable `field_id`;
- sheet, header cell, data-entry cell/range, and displayed title;
- normalized title without replacing the original title;
- description, instruction, comment, or note;
- data type and format;
- required/optional/conditional/unknown status;
- allowed values and their source;
- formulas and validations;
- upstream and downstream dependencies;
- product-discovery/filter role, if evidenced;
- evidence references;
- confidence/status classification;
- unresolved questions.

### 6.3 `rule_catalog.json`

Normalize each macro, formula, validation, or documented condition into a rule with:

- stable `rule_id`;
- trigger;
- condition;
- action or consequence;
- affected fields;
- source evidence;
- classification (`OBSERVED`, `DERIVED`, and so on);
- whether the rule has been dynamically executed;
- whether Chewy has externally validated it.

Do not replace the original VBA/formula text; store a normalized interpretation alongside it.

### 6.4 `dependency_graph.json`

Represent nodes and directed edges for:

- fields and selections;
- named ranges and validation lists;
- formulas;
- macros and event handlers;
- visibility/requiredness/value-domain changes;
- terminal validation outcomes.

Each edge must state the evidence supporting the dependency.

### 6.5 `branch_catalog.json`

Each branch must include:

- stable `branch_id`;
- human-readable name;
- ordered decision path;
- triggering selections;
- active, required, optional, forbidden, and inapplicable fields;
- allowed-value constraints;
- rules and graph edges covered;
- evidence and remaining uncertainty;
- expected workbook validation result;
- actual workbook validation result, when executed;
- expected Chewy result, clearly marked as a hypothesis until externally tested;
- sample artifact and manifest references;
- external result status.

### 6.6 `evidence_ledger.json` and `uncertainty_register.json`

The evidence ledger assigns stable evidence IDs. The uncertainty register records ambiguities, hypotheses, conflicts, blocked inspection, password-protected VBA, unavailable external dependencies, and questions requiring user input.

Never erase an uncertainty merely because a later interpretation seems likely. Resolve it with evidence and record the resolution.

## 7. Work Phases and Required Checkpoints

Cursor must complete one phase, write the checkpoint report, run relevant tests, and summarize unresolved issues before proceeding.

### Phase 0: Autonomous setup, environment, and preservation preflight

1. Safely bootstrap the repository according to Section 0.
2. Auto-detect the single supplied workbook or ask only if detection is ambiguous.
3. Hash and inventory the source without saving it.
4. Detect operating system, Python version, Excel desktop availability, and relevant analysis tools.
5. Determine whether static VBA extraction is possible.
6. Determine whether real Excel macro execution is possible, without executing any macro.
7. Inventory sheets and identify the probable entry sheet with evidence.
8. Create `config/project_config.yaml` with derived facts and conservative defaults.
9. State all feature-preservation risks before selecting or installing a library.

Required output: `reports/checkpoints/00_preflight.md`.

Stop conditions:

- source workbook cannot be copied safely;
- source hash changes unexpectedly;
- workbook or VBA is encrypted/password-protected;
- intended entry sheet is ambiguous and not user-confirmed;
- proposed toolchain could destroy workbook features.

Important technical constraint: Python libraries can inspect many `.xlsm` structures but generally do not execute VBA or reproduce Excel's full calculation engine. On Windows, controlled Excel COM automation may be needed for dynamic macro tests. Do not claim that static parsing proves runtime behavior.

### Phase 1: Static workbook inventory

Inspect all worksheets and workbook-level features, including:

- sheet role, visibility, protection, used cells, merged cells, and headers;
- tables and named ranges;
- formulas and cross-sheet references;
- data validations and dropdown sources;
- conditional formatting;
- comments, notes, instructions, and hidden support data;
- VBA modules, procedures, worksheet/workbook events, and form controls;
- external links, connections, Power Query, or add-in dependencies.

Required outputs:

- `truth/workbook_manifest.json`
- `reports/workbook_inventory.md`
- `reports/macro_inventory.md`
- `reports/checkpoints/01_static_inventory.md`

### Phase 2: Field, rule, and dependency mapping

1. Build the field and option catalogs.
2. Normalize workbook logic into the rule catalog.
3. Build the dependency graph.
4. Identify disconnected fields, unreachable options, cycles, ambiguous dependencies, and logic concentrated behind a single high-impact selection.
5. Produce a readable field dictionary without losing source fidelity.

Required outputs:

- `truth/field_catalog.json`
- `truth/option_catalog.json`
- `truth/rule_catalog.json`
- `truth/dependency_graph.json`
- `truth/evidence_ledger.json`
- `truth/uncertainty_register.json`
- `reports/field_dictionary.md`
- `reports/checkpoints/02_logic_map.md`

### Phase 3: Branch enumeration and coverage design

1. Enumerate distinct rule paths from initial inputs to terminal validation outcomes.
2. Separate valid, invalid, ambiguous, and unreachable paths.
3. Collapse only demonstrably equivalent paths.
4. Define coverage metrics:
   - decision-edge coverage;
   - rule coverage;
   - requiredness-state coverage;
   - allowed-value-domain coverage;
   - macro/event-handler coverage when executable;
   - terminal valid-branch coverage.
5. Create at least one sample specification per known-valid terminal branch.
6. Optionally add negative or boundary cases, clearly separated from expected-valid samples.

If the analysis finds 25 or 50 distinct valid terminal branches, create 25 or 50 valid sample specifications respectively. Do not reduce them merely to save time. Conversely, do not inflate the count by treating inconsequential dropdown combinations as different branches.

Required outputs:

- `truth/branch_catalog.json`
- `reports/branch_coverage.md`
- `reports/checkpoints/03_branch_catalog.md`

This checkpoint requires user review before mass workbook generation. Cursor must summarize the discovered branch count, confidence, unresolved questions, expected number of files, estimated generation time, and estimated model/tool workload.

### Phase 4: Sample workbook generation and workbook-side validation

For each approved valid branch:

1. Begin from a fresh byte-for-byte working copy of the original workbook.
2. Populate only approved input cells on the confirmed product-entry sheet.
3. Use evidence-supported synthetic values or user-supplied product data.
4. Record every inserted value and its provenance in a sidecar manifest.
5. Preserve macros and workbook structure.
6. If macro execution is approved and Excel is available, execute only documented macros in an isolated working copy.
7. Record macro names, start/end times, exit status, workbook messages, changed cells, and final validation state.
8. Reopen and integrity-check the artifact without overwriting it.
9. Hash the generated file.

Recommended naming:

```text
BRANCH-0001__category__short-description__expected-valid.xlsm
BRANCH-0001__manifest.json
```

Never call a workbook “working” solely because it opens or a macro displays no error. Use `expected-valid-workbook` until Chewy confirms acceptance; use `chewy-accepted` only after external validation.

Required outputs:

- one `.xlsm` per approved valid branch;
- one sidecar manifest per sample;
- automated integrity and coverage test results;
- `reports/checkpoints/04_generated_samples.md`.

### Phase 5: Package for controlled external testing

Create a ZIP containing:

- generated sample workbooks;
- sample manifests;
- branch index CSV/JSON;
- workbook and artifact hashes;
- upload tracking template;
- a concise README explaining which files are expected-valid and why.

The package must not contain the immutable source workbook unless explicitly approved.

External Chewy uploads remain manual. Never automate submissions or upload confidential data without explicit authorization.

Required output:

- `generated/packages/chewy_branch_samples_vNN.zip`
- `reports/checkpoints/05_external_test_package.md`

### Phase 6: Chewy result ingestion and reconciliation

Begin this phase only after external results are returned and the feedback branch is created.

1. Preserve each raw Chewy result/error file and hash it.
2. Link each result to `branch_id`, sample hash, upload date, and test run.
3. Normalize errors without deleting raw messages or codes.
4. Compare workbook expectation to Chewy outcome.
5. Categorize discrepancies:
   - workbook accepted / Chewy accepted;
   - workbook accepted / Chewy rejected;
   - workbook rejected / Chewy accepted;
   - both rejected;
   - inconclusive or transport/process error.
6. Update external-validation status while retaining the original hypothesis and history.
7. Identify hidden Chewy-side constraints only as hypotheses until repeated or documented evidence supports them.
8. Generate targeted regression samples for each corrected rule.

Required outputs:

- normalized external-result records;
- `reports/discrepancies.md`;
- updated branch/rule external-validation fields;
- `reports/checkpoints/06_chewy_reconciliation.md`.

## 8. Attribute and Filter Recommendation Policy

Workbook mapping alone does not justify merchandising advice. Recommendation logic must use truthful product evidence and clearly distinguish mandatory fields from optional discovery attributes.

For any candidate Chewy filter or attribute, evaluate:

1. **Eligibility:** Is the product factually eligible for the attribute?
2. **Evidence:** Is the claim supported by packaging, manufacturer data, authoritative documentation, or user-confirmed information?
3. **Shopper intent:** Does the attribute answer a meaningful way customers search, compare, or exclude products?
4. **Discrimination:** Does it materially distinguish the product in its category?
5. **Specificity:** Is the attribute more precise and useful than a broader redundant alternative?
6. **Category convention:** Is it normal and understandable for this type of product?
7. **Risk:** Could the value mislead customers, create compliance concerns, or produce an inconsistent listing?
8. **Redundancy:** Does another chosen attribute already cover the same intent?

Do not assume that adding every technically applicable filter improves visibility. Over-selection can reduce precision, create contradictory classification, or expose the listing to irrelevant searches. Until Chewy documentation or measured results establish ranking behavior, treat claims about Chewy search visibility as hypotheses.

If limited to a fixed number of filters, rank candidates using an auditable scoring table. Recommended priority order:

1. mandatory or category-defining attributes;
2. high-intent factual attributes central to purchase decisions;
3. strong differentiators supported by product evidence;
4. useful secondary refinements;
5. broad, redundant, weak, or speculative attributes.

The system must output the full candidate set, the selected set, exclusions, evidence, scoring rationale, and uncertainties. It must not invent product claims to fill empty fields.

## 9. Later Product-Intake Workflow

After the workbook schema is reliable, the system may support a guided workflow:

1. Accept a product description and authoritative source materials.
2. Classify the product using evidence-supported paths in the branch catalog.
3. Generate the required, conditional, optional, forbidden, and unresolved field schema for that product.
4. Ask the user only for missing information that materially affects completion or branch selection.
5. Validate supplied answers against workbook rules.
6. Suggest optional values only when supported by evidence, marking them as recommendations requiring approval.
7. Produce a completion report distinguishing:
   - supplied facts;
   - extracted facts;
   - derived values;
   - recommendations;
   - unresolved required information.

The system must not fabricate missing factual product information. It may create a research request describing what evidence is needed and where it might be found.

## 10. Testing Requirements

At minimum, implement tests for:

- source immutability and hash stability;
- schema validation for every JSON root of truth;
- stable IDs and referential integrity;
- every dependency edge referencing valid nodes and evidence;
- every branch referencing valid rules and fields;
- branch uniqueness/equivalence logic;
- valid terminal-branch sample coverage;
- populated cells matching each sidecar manifest;
- generated workbooks reopening successfully;
- VBA presence and project hash/checks appropriate to the selected toolchain;
- prohibited modification of non-input sheets/cells unless documented;
- package manifest matching ZIP contents and hashes;
- external result linkage to the exact submitted artifact.

Tests must distinguish **not tested**, **blocked**, **passed**, and **failed**. Lack of a failure is not a pass.

## 11. Definition of Done for the First Experiment

The first experiment is complete only when:

- the original workbook remains unchanged and hash-verified;
- the intended entry sheet is user-confirmed;
- fields, dropdowns, rules, VBA, and dependencies are inventoried with evidence;
- unknowns and inaccessible logic are explicitly recorded;
- distinct valid terminal branches are enumerated with documented equivalence decisions;
- each approved valid branch has a generated sample and manifest, or an explicit technical blocker;
- generated samples preserve required workbook features;
- coverage and integrity tests pass or show explicit failures;
- a reproducible ZIP and upload index are produced;
- no sample is labeled Chewy-accepted before Chewy actually accepts it.

## 12. Initial and Follow-Up Prompts

The user may provide this file and the workbook together without preparing the repository structure. Use this initial prompt:

> Read the supplied Markdown contract completely, inspect the supplied Chewy macro-enabled Excel workbook, and follow the contract. Begin safely, perform all work you can support with evidence, and return the required consolidated preflight report and any blocking questions. Do not overwrite the source workbook, guess at ambiguous workbook meaning, execute macros without permission, or upload anything to Chewy.

After Cursor returns its consolidated preflight and questions, the user's second prompt can answer those questions and authorize the next bounded phase. Suggested form:

> Here are the answers to your numbered questions: [ANSWERS]. Update the configuration and evidence records. Proceed through the approved static-analysis phases and stop at the Phase 3 branch-catalog checkpoint. Do not execute macros or mass-generate sample workbooks unless I explicitly authorize those actions.

After the user reviews the Phase 3 catalog, a later authorization should explicitly state whether Cursor may generate all approved expected-valid samples and whether it may execute macros through desktop Excel.

## 13. Cursor Behavior Expectations

- Work phase by phase instead of attempting the entire project in one agent run.
- Keep changes small enough to inspect in Git diffs.
- Commit at accepted checkpoints, not after every speculative change.
- Do not silently change schemas after artifacts depend on them; version schema changes.
- Explain why each dependency or package is needed before adding it.
- Prefer deterministic scripts and machine-readable outputs over unrepeatable narrative analysis.
- Never claim workbook, macro, or Chewy validation that was not actually executed.
- Stop and ask when a decision would materially alter the branch model, source workbook, external submission, cost, or data handling.

## 14. Known Limitations to Report Honestly

- Static VBA inspection may be incomplete if the project is locked or obfuscated.
- Excel behavior can depend on desktop Excel version, calculation mode, locale, add-ins, external connections, and trusted-location settings.
- Many Python spreadsheet libraries do not execute VBA and may not preserve every advanced Excel feature during saves.
- Data-validation formulas and named ranges can be dynamic and require Excel calculation to resolve accurately.
- Chewy can enforce server-side rules absent from the workbook.
- A clean workbook macro result is evidence of workbook-side validation only, not proof of Chewy acceptance.
- Search-ranking or listing-visibility effects cannot be asserted from the workbook alone.
