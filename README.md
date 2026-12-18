# UC8 — Audit Work Program Agent

> AI assisted with this standards update in preparation for the SAAF symposium on 8 December 2026. The evidence references show what was checked. Maintainer approval and audit assurance are separate decisions.

Part of the Standard Audit Agent Framework (SAAF).

## What it does

UC8 turns a Risk & Control Matrix (RCM) into an engagement planning draft for auditor and CAE review, mapped to GIAS 13.5 (resources) and 13.6 (tasks, methods and assignments). It drafts one Test of Design and at least one Test of Effectiveness per control, evaluates six sufficiency flags, and allocates hours across auditors with matching skills. The resource summary lists every auditor, including those with zero assigned hours. Unassigned steps and overruns are flagged for review.

## Install and run the offline demo

Use Python 3.10 or 3.12 and install the hash-locked runtime dependencies into an isolated environment.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python work_program_generator.py --demo --output outputs/demo/work_program.json
```

The demo uses the checked-in fictional [RCM](examples/synthetic/rcm.json), [resource directory](examples/synthetic/resources.json) and [authored answers](examples/synthetic/responses.json). It exercises the same contracts, scheduling and exporters without loading `.env` or contacting Anthropic. Expect three control entries from two risks, six test steps and a one-hour inventory-auditor overrun. The outputs identify the run as synthetic and the scope is Jan–Dec 2025.

## Run on approved input

Supply `ANTHROPIC_API_KEY` in the environment or in a local `.env` created from [the example](.env.example). Set `AUDIT_SCOPE_PERIOD` when the default `Jan-Dec 2025` is unsuitable. Use synthetic data while developing. Obtain approval for the RCM, the input data and the provider processing before running on engagement material.

```sh
python work_program_generator.py \
    --rcm path/to/approved-rcm.json \
    --resources path/to/approved-resources.json \
    --output outputs/work_program.json
```

The provider path sends one request per control occurrence. Before the POST it writes a private local checkpoint beside the requested output. It records the returned batch ID before polling or reading results and checkpoints each verified result. The result request uses the finished metadata for that exact ID and the documented HTTPS endpoint on the configured provider. An unexpected identity, URL or redirect cannot supply batch results. [Claude API Reference](https://platform.claude.com/docs/en/api/messages/batches/results).

For an unfinished known batch, rerun the same command with `--resume`, the same input bytes and output path, and the same provider, model and scope. This retrieves the existing batch. Changed inputs or requests, a missing batch ID and a previous completed run block the resume. If the submission outcome is unknown, reconcile it with the provider before submitting anywhere, including under a new output path. A polling timeout can occur while the provider still has the batch.

Use a dedicated output directory per active run. After an interruption, confirm the process has stopped before clearing its local run lock. Keep the hidden `.<output-stem>.uc8-batch/` checkpoint with the private run records. It includes prior generation statuses and verified response text. The first verified receipt and any distinct later receipt for the same request are kept separately. A contradiction remains incomplete on every retrieval. Preserve the checkpoint and bring both receipts to the provider and reviewer for reconciliation before making a new run decision. Older candidate checkpoint formats are preserved and refused for automatic resume because they lack the current receipt guarantees.

A demo checks for a provider checkpoint under the run lock. Use a distinct output stem for a demo when the requested stem already belongs to a provider run.

## Input contracts

- [UC7 RCM 2.0.0](schemas/uc7-rcm-input.schema.json) is the consumer contract for the hierarchical `risks[].stage1`, `stage2.controls[]` and `stage3` format. UC8 accepts the additional fields of the [archived UC7 producer schema](Input/rcm-schema.json). It validates its own consumed fields and cross-references before submitting a batch. Empty control hierarchies, duplicate risk IDs, repeated control IDs within the same risk, orphaned or duplicate IT assessments, and ambiguous JSON are input errors. A control ID may occur under different risks. Optional source fields such as an unknown control owner go to the draft as `null`.
- The [resource directory](schemas/resource-directory.schema.json) is an array of named auditors, their skills and nonnegative available hours. Names must be unique, ignoring case and surrounding whitespace. A step matches a skill by its label under the same normalization. The available-hours balance is shared across all skills. Hours are added and compared as decimals before export.

`Input/rcm_output.json` and `Input/resource_directory.json` are the historical default paths for the provider command. Use `--demo` for the isolated synthetic example. The CLI checks all artifact and checkpoint destinations against its input files before starting a run.

### Tabular Excel and Word input

The existing `--rcm` option also accepts `.xlsx` with a single visible
worksheet named `RCM`, or `.docx` with one top-level table. Use one row per
risk/control occurrence, starting with the column names:

| Risk ID | Risk | Inherent risk rating | Control ID | Control |
|---|---|---|---|---|
| R-1 | An approved record could be missing. | High | C-1 | Check approved records. |

`Risk ID`, `Risk`, `Inherent risk rating` and `Control ID` are required.
Use `Low`, `Medium` or `High` for the risk rating. The agent will stop on a
missing rating. Optional columns are `Risk category`, `Source references`,
`Control`, `Control owner`, `Frequency`, `Execution type`, `Control nature`,
`Evidence type`, `Control significance` (`Key` or `Non-Key`),
`Recorded design effectiveness` and `IT control reliability`. The two
assessment fields describe prior RCM input. Separate source references with semicolons. Use
consistent risk details when repeating a risk ID for multiple controls.

The `--resources` option also accepts `.xlsx` with a single visible worksheet
named `Auditors`. Use the columns `Name`, `Skills` and `Available hours`.
Separate skill labels with semicolons and enter hours as numbers. Without a
policy, `Seniority` is optional and descriptive. With `--assignment-policy`,
each auditor must supply `Seniority` for allocation. Use approved role names
or pseudonyms in these files.

```sh
python work_program_generator.py --rcm approved-rcm.docx \
    --resources approved-auditors.xlsx --xlsx-layout review --output outputs/review.json
```

The first row contains the unique column headings. Use General cell formatting
in Excel, or Text for text cells, and visible plain text in Word table cells.
Office inputs are limited to 2,000
data rows per table, an 8 MiB file and a 32 MiB expanded package with at most
256 parts. The adapter rejects external relationships, macros, unsupported
table shapes, formulas, hidden input, unresolved Word revisions,
conditional Excel formatting and inherited row or column cell styles.
Copy the approved values into the table before
running. Validation and translation happen locally before submission.

The exact Office bytes are hashed for the existing resume and publication
checks. The report's `rcm_pointer` addresses the normalized UC7 data, and
`upstream_references` includes the original Excel worksheet row or Word table
row for each control. Keep the approved source file to resolve that reference.
The model sees the normalized data in the ordinary provider flow.

#### Use an authoritative JSON companion

Pair the approved Office table with the UC7 JSON export when planning needs
the full RCM context, including a UC6 evidence binding carried by that export.

```sh
python work_program_generator.py --rcm approved-rcm.xlsx \
    --rcm-context approved-rcm.json --resources approved-auditors.xlsx --output outputs/review.json
```

The Office table must cover every risk/control pair in the JSON export and
agree on all supported risk, control, and prior assessment fields. The order
of controls and source references may differ. UC8 uses the authoritative
JSON pointers and source references and adds the physical Excel or Word row.
When the JSON export carries the UC6 v2 evidence binding, relevant planning
requests include the mapped system, report, IPE level, ITGC dependencies and
control procedure. IT-dependent controls require a system name. An IPE
grade other than `N/A` requires a report name. Include the context fields in
the data-processing approval for provider runs. The binding records source
context for planning.

The report, trace and checkpoint store the exact Office digest in
`rcm_sha256` and the exact companion digest in `rcm_context_sha256`. Keep both
approved files for verification, and supply both unchanged when resuming.

Thank you to Floris Stokkers for specifying the Excel and Word intake and to
The RCM Rangers for documenting the Excel-based workflow. This addition was
prepared with AI assistance for the SAAF symposium on 8 December 2026,
without prior individual coordination. This repository's table layout is an
implementation contract for UC8.

## Optional auditor assignment policy

Use `--assignment-policy JSON` to apply a methodology and risk matrix. For an
offline example, the policy demo uses a separate synthetic roster with seniority:

```sh
python work_program_generator.py --demo \
  --assignment-policy examples/synthetic/assignment-policy.json \
  --xlsx-layout review --output outputs/policy-demo.json
```

### Policy fields

| Field | Contract |
|---|---|
| `format` | Required. `saaf.uc8.assignment-policy/v1`. |
| `default_minimum_seniority` | Required. `junior`, `senior`, `manager` or `specialist`. Manager and specialist have the same rank. |
| `rules` | Required array. Each rule has a unique `methodology` and `risk_rating` pair, a `minimum_seniority` and optionally `one_of_skills` (an array of skill tags). An omitted or empty skill array adds no skill restriction. |
| `minimum_utilisation_percent` | Optional integer from 0 to 100. Below-threshold assignments receive the advisory `UNDERUTILISED` status when available hours are positive. Exact equality satisfies the threshold. |

Use `inquiry`, `observation`, `inspection`, `re-performance` or `analytical`
(`analytical procedure` is an alias) and `low`, `medium` or `high` for the
inherent risk rating from the RCM. Values and skill tags are compared after
trimming and case folding. For a recognised pair without a rule, UC8 uses
`default_minimum_seniority`. With a policy, every JSON auditor or Excel roster
row must supply `seniority`. A matching requested skill tag is mandatory, along
with the minimum seniority and at least one of any additional rule skill tags.
Unknown or compound methodologies and tasks without an eligible auditor remain
unassigned. `ASSIGNMENT_POLICY_GAP` identifies each affected control occurrence,
and its resource alerts identify the unassigned steps and reasons.

UC8 selects the eligible auditor with the most remaining hours, using roster
order on ties. The existing capacity overrun remains a resource alert. With no
policy supplied, UC8 uses the existing skill and capacity matching. A policy
without a utilisation threshold produces no underutilisation check.

The tracked sample reproduces the ten rules and seniority ranks in Floris
Stokkers' work-program plan (§6). Its 50% utilisation threshold is for the
synthetic demo only. Use an approved engagement policy for real planning.
Supervisor and oversight overrides remain open for agreement on who may
approve a reassignment and how approval is evidenced.

The JSON report, log and batch checkpoint bind the supplied file's exact bytes
as `assignment_policy_sha256`. Markdown, Excel and Word include this digest.
To resume a provider run, supply the same policy with unchanged bytes. The
policy is applied locally after task generation and stays out of the task prompt.
Python callers pass the original bytes as `assignment_policy_bytes` to
`generate_work_program`, which derives the digest from the same bytes.

Thank you to Floris Stokkers for specifying the deterministic matching matrix.

### Optional evidence for sampling

Use `--population-evidence JSON` to supply record identifiers from a
reconciled, in-scope export. A version 1 file has four fields:

| Field | Value |
|---|---|
| `version` | `1`. |
| `rcm_sha256` | SHA-256 of the exact selected RCM JSON. For an Office RCM this option requires `--rcm-context`, whose authoritative JSON supplies the digest. |
| `scope_period` | The exact run period, for example `Jan-Dec 2025`. |
| `populations` | One or more objects with `rcm_pointer`, `population`, `source_ref` and `record_ids`. |

Each row names one original RCM control occurrence, the population as defined
in the test of effectiveness, an export reference and the complete list of
unique opaque identifiers. The population wording must match the test
after trimming outer whitespace. Supply evidence only after checking its
source, period and completeness. The software counts the supplied records.
Operational ownership of the source and adequacy of the sampling method
remain part of review.

A nonblank rationale, the scope-specific 100/101 boundary and unknown
populations are handled by the existing CO-3.2 check. An unmatched population
retains the review flag for a small unjustified sample. Invalid evidence is
refused before the provider call. The JSON, log and batch checkpoint bind the
original bytes as `population_evidence_sha256`. Markdown, Excel and Word show
the digest. The file, record identifiers and source reference stay local.
Use the same file when resuming a provider run.
This follow-up was prepared with AI assistance for the SAAF symposium on
8 December 2026, without prior individual coordination.

## Output contracts

| Artifact | Contents |
|---|---|
| `work_program.json` | [Versioned contract](schemas/work-program.schema.json) with draft status, batch status, control plans/error entries, resource summary and trace |
| `work_program.md` | Planning draft and generation status, then the tests, failed controls and resource alerts |
| `work_program.xlsx` | Run Status, Work Program (one row per test step or failed control) and Resource Summary |
| `work_program_log.json` | The `run_log` from the main JSON, including actual prompts, returned text, token counts, batch ID and response status for provider runs |

`complete` means every expected occurrence received exactly one response that passed the planning contract. A missing objective for a described control is a planning error. Resource exceptions and sufficiency flags still require review. A missing, failed, duplicated, unexpected or invalid response, or a batch retrieval, decode or transport problem, makes the run `incomplete` and the CLI exit nonzero. Incomplete artifacts retain verified entries and identify failed occurrence request IDs and batch-wide issues. During a resumed run a verified checkpoint row can be retained when the current retrieval omits it. The run remains incomplete until a single retrieval has every valid response. Invalid inputs stop before artifact generation.

Each entry contains its original `risk_id`, `control_id`, RCM JSON Pointer, request ID and upstream references when supplied. Across risks, a shared control ID has one unique deterministic request ID per occurrence. Use the risk ID with the control ID, or use the request ID, to join occurrence-level records. The report and log record SHA-256 digests of both inputs. CLI digests cover the exact bytes read. The in-process interface defaults to sorted, compact UTF-8 JSON digests. Structured planning fields cannot carry test conclusions or observed exceptions. These outputs can contain sensitive engagement information, including the prompt and raw response in both JSON files. Use `contracts.validate_work_program(report)` when consuming the JSON in Python. It applies the structural schema and correlates occurrence counts, request and response records, provenance, status and token totals.

### Proposed computer-assisted audit tests (CAATs)

UC8's prompt asks for a full-population analytical proposal when the RCM grounds
both a plausible population source and a repeatable rule. The proposed tool and
approach use the existing `caat_tool` and `caat_pseudocode` fields. The plan
identifies the source, period, required business fields, reconciliation, test
rule, retained evidence and how to confirm candidate exceptions. Physical data
mappings, access and coverage that have yet to be verified are items to confirm.
Auditor and data-specialist review of suitability remains open. Manual or other
non-candidate steps and steps with insufficient context use null for both fields.
The model may record details to confirm in `model_notes` through its response.

For new generation, a proposal requires two nonblank fields. An incomplete or
blank pair produces an error entry for the affected control, an incomplete
publication and a nonzero exit. The raw response stays available in the log.
Previously committed publications remain readable. The prompt is part of the
provider request signature. To resume an older batch, use the UC8 revision that
submitted it.

The [authored synthetic example](examples/synthetic/caat) pairs a proposed
full-population duplicate-payment procedure with a paper-only register. The
local native-batch test replays these answers through mocked HTTP responses.
It checks generation, review labels and rejection of an incomplete proposal.
It exercises the planning contract and leaves technical feasibility and
execution to reviewers.

Thank you to Floris Stokkers, Frank van Dissel and Lauren Browne for specifying
CAAT opportunities and population-wide testing. This follow-up was prepared
with AI assistance for the SAAF symposium on 8 December 2026, without prior
individual coordination.

### Four-sheet review workbook

Use the optional layout from Floris Stokkers' work-program plan:

```bash
python work_program_generator.py --demo --xlsx-layout review --output outputs/review.json
```

The workbook contains **Summary**, **Work Program**, **Resource Summary** and
**Quality Alerts**. Summary identifies the draft, generation, input digests and
coverage. It shows planned test steps, estimated and available hours, and the
count of steps with a proposed CAAT tool and approach. Work Program uses blue for design, green
for effectiveness and purple for an effectiveness step with a CAAT proposal.
It includes the skill, proposed approach and a pointer into the committed JSON.
The resource sheet shows each auditor's assigned and available hours with the
existing OK/OVERRUN status. With an explicit utilisation threshold, it also
shows the advisory UNDERUTILISED status. Quality Alerts lists recorded
generation problems, test-design flags and resource alerts with exact report
pointers and suggested reviewer actions. Control-specific rows also identify
the RCM occurrence and request. A completed generation still requires auditor
and CAE review before fieldwork.

The standard three-sheet layout is the default. The review option changes
the Excel view within the same publication. Repeat `--xlsx-layout review`
when resuming a provider run if the new workbook should use this layout. Use
`--verify-publication --output outputs/review.json` to locate the matching
JSON and workbook. The option covers export of the existing validated plan,
including incomplete drafts. Numbers Excel cannot represent exactly are stored
as text. Overlong text is marked as an excerpt and the full value is in the
committed report.

Thank you to Floris for specifying the workbook views. This follow-up was
prepared with AI assistance for the SAAF symposium on 8 December 2026,
without prior individual coordination. It builds on the original UC8
work-program contribution and keeps the existing output available.

### Editable Word export

After generating a work program, export the current verified publication:

```sh
python work_program_generator.py --demo --output outputs/review.json
python work_program_generator.py --output outputs/review.json --export-word outputs/review.docx
```

The export verifies the published four-file set before rendering. It reads the
exact committed JSON, makes no model call and leaves the publication intact.
Choose a new `.docx` filename in an existing folder outside UC8's internal
directories. The editable document
identifies the planning draft, generation, JSON digest, unprocessed controls
and RCM references. It includes planned procedures, recorded issues and
resource assignments. The JSON receipt includes the source generation, source
digest and Word file digest. Auditor and CAE review are still required.

Thank you to Floris Stokkers and the RCM Rangers for the Word export proposals.
This follow-up was prepared with AI assistance for the SAAF symposium on
8 December 2026, without prior individual coordination.

### Publication and recovery

The CLI renders the four artifacts and a SHA-256 commit record into one versioned local directory. The familiar output names are relative symlinks through a single generation pointer. After a stopped process they lead to the previous generation or the newly committed generation. Previously committed bytes remain in the private publication directory. Use a local filesystem that supports symlinks, atomic rename and directory synchronization.

Pin one generation before reading or copying several files. The verifier checks the commit record and each artifact's bytes, prints the generation's status, and returns paths that will keep referring to that set even if a later run publishes another one.

```sh
python work_program_generator.py --verify-publication --output outputs/work_program.json
```

A verified publication may contain an explicitly incomplete work program. Generation identifiers in JSON, Markdown, Excel and the trace allow detached copies to be compared. The commit record verifies local consistency and is unsigned. `contracts.validate_work_program` checks the report's internal relationships. To verify source attribution, also compare the recorded input digest and resolve the pointers against that RCM.

If all four ordinary legacy files exist at the requested names, their bytes are retained as an unverified snapshot during the first successful conversion. A partial legacy set stays in place and requires another output stem. Keep the private `.<output-stem>.uc8-publication/` directory with the working aliases. Apply the engagement's retention policy to the generations, checkpoint and any copied files. The proof covers process interruption on a local filesystem. Checkpoint status can lag an already committed generation if the process stops after publishing and before recording its outcome.

## SAAF handoffs

[UC7 RCM Builder](https://github.com/SAAF-Project/RCM-Builder) exports RCM 2.0.0 JSON.
UC8 reads the approved file via `--rcm`, using its own
[input contract](schemas/uc7-rcm-input.schema.json). The agent installs and runs
independently. Each draft entry links to its risk, control and exact source
position. If the same control ID is used across risks, use the risk ID or the
request ID to identify the occurrence. Keep the source files alongside the
recorded hashes. The finding interface and live UC9 validation remain open.

### Reproduce the automated handoff

With the UC8 development environment installed, supply a clean, reviewed local
RCM Builder checkout and a Python from its installed environment. This runs
the producer on its checked-in synthetic deduplication fixture, then passes the fresh bytes
to UC8 with an in-memory provider transport. The negative case checks that UC8
rejects a duplicate within one risk before provider access. It uses no API key
or live provider. The standard UC8 CI suite runs entirely inside this repository.

```sh
SAAF_RCM_REPO=/absolute/path/to/RCM-Builder \
SAAF_RCM_PYTHON=/absolute/path/to/RCM-Builder/.venv/bin/python \
SAAF_RCM_REVISION=04c6a3ce0894938cef35923a2a5ef94f5dc98554 \
python -m pytest -q tests/rcm_handoff_check.py
```

### Related plans

The [SAAF plan mapping change](https://github.com/SAAF-Project/SAAF-Project/pull/168)
keeps Inge Garretsen's primary UC8 plan and links the related proposals by
Frank van Dissel and Lauren Browne, and by Floris Stokkers. The RCM Rangers
workflow remains a separate plan. This repository is the shared destination
for the tested RCM-to-work-program functionality. Supervisor and
oversight approval, CAAT suitability and the UC9 review flow remain separate
acceptance items.

## Tests, dependencies and CI

```sh
python -m pip install --require-hashes -r requirements-dev.txt
python -m pip check
python -m pytest -q
```

The runtime and development locks include pinned transitive dependencies and hashes. They are generated from `requirements.in` and `requirements-dev.in` using the commands in the lockfile headers. Update both locks together. CI tests the explicit pull-request head or push commit on Python 3.10 and 3.12, checks the SAAF standards on that same revision and runs the separately pinned Customs scanner on the pull-request merge commit. The scanner treats contribution files as data. Tests use synthetic input and stub the provider boundary.

## Guardrails, model and data residency

- Provider mode uses Anthropic Message Batches with the model set in `work_program_generator.py`. Each request includes the corresponding RCM control context and the auditor pool. Processing region and retention are governed by the account’s provider terms. The offline demo uses only its bundled sample data.
- The draft goes through auditor and CAE review before fieldwork. CAAT fields contain planning suggestions for authorized reviewers. UC8 performs no fieldwork and executes no CAAT code.
- Keep credentials in environment variables. Store engagement inputs and the four outputs in a restricted location outside Git. Apply the engagement's retention policy to raw prompts and responses. Report a vulnerability privately under the [SAAF organization disclosure policy](https://github.com/SAAF-Project/.github/blob/main/SECURITY.md).

## Limitations

Sufficiency checks that read free text are heuristic. They cannot establish evidence sufficiency, resolve role-to-person independence, or establish audit results. Batch completion is separate from audit quality. Review [the criteria and validation record](AUDIT-CRITERIA.md) for the scope of tested and judged claims.

## License, contact and plan

SAAF uses the [MIT licence](LICENSE) for its original work. See [coverage and exceptions](NOTICE.md) for the contributions covered here. Other authors retain their rights. Quarterly review ownership is pending confirmation. The audit criteria identify Olaf de Vriend as maintainer. Use the repository issue tracker for general project questions and the shared policy above for vulnerability reports.

Original plan by Inge Garretsen, [inge-garretsen-audit-work-program-agent](PLAN%20inge-garretsen-audit-work-program-agent.md). The [SAAF plan index contains the source plan](https://github.com/SAAF-Project/SAAF-Project/blob/main/plans/hackathon-2/inge-garretsen-audit-work-program-agent.md).
