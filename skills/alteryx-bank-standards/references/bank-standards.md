# Workflow standards (style guide)

The house style for Alteryx workflows across the bank, whichever team builds them. `ayx_build.py` produces it by default and `ayx_validate.py` checks it; the rule ID is given where a check exists. This is a proposed standard assembled from Alteryx guidance and common Center of Excellence practice. It has not been ratified by the bank's Alteryx CoE or model risk function: treat it as a draft for their review.

## Readable canvas (no spaghetti)

A reviewer must be able to follow any record from input to output with a finger, without doubling back. These rules are enforced: the builder lays workflows out this way and refuses to save a tangled one, and the validator checks every file whoever or whatever drew it.

| Rule | Why | Check |
|---|---|---|
| Flow runs left to right only. No connector points backwards. | One reading direction | L301, P114 |
| Stages are Tool Containers in flow order: `01 Inputs`, `02 Cleanse & Type`, `03 Business Logic`, `04 Controls & Recon`, `05 Outputs`. Data never flows from a later stage to an earlier one. | The canvas reads like a sentence | L306 |
| The main flow is one lane across the top. The controls container is a second lane directly underneath. | Control taps drop down out of the way instead of cutting across the logic | builder |
| Tools sit on one grid: a column per step, a row per parallel branch. | Lines are straight wherever a tool follows its main input | builder |
| A tool is level with its main input. Side branches step to their own row. | The spine of each stage is a straight line | builder |
| No connector runs through another tool. | A line through an icon reads as a connection that is not there | L304 |
| Connectors rarely cross: at most 2, plus 1 per 20 connections. | Crossings are what makes a canvas a net | L303 |
| No overlapping tools; every tool inside its container's box; containers do not overlap. | | L302, L305 |
| At most 15 tools in a container. | A stage that needs more is two stages, or a macro | L307 |
| Outputs line up in one column at the right. | The eye lands on what the workflow produces | builder |
| No wireless connections, and no container left disabled. | Hidden wiring is the opposite of readable | review |

Container colours: inputs blue, cleanse grey-green, logic violet, controls red, outputs green. A stage with nothing in it is left out, not left empty. Add a suffix when it helps: `01 Inputs (In-DB)`.

### Wiring that draws cleanly

How a flow is wired decides whether it can be drawn cleanly at all. Apply these when designing, before any tool is placed.

- **Upper stream into the upper anchor.** On two-input tools the first anchor is drawn on top (Join `Left`, Append Fields `Targets`). Connect the stream that arrives from higher on the canvas to it. Because the controls lane sits under the main flow, a fresh control total arrives from above: it goes to `Targets`, and the running row continues along `Source`.
- **List parallel inputs in the order they are consumed.** Three inputs joined as A+C then +B draw without a crossing only if their rows are A, C, B.
- **Append control totals in the order they become available**, left to right, so the running row is one straight line with totals joining it one at a time.
- **Tap once, near the source.** Take a control total from the tool that produces the stream, directly below it, not from three stages downstream.
- **Keep fan-out small.** One tool feeding many distant tools is the start of a net. Put a Select or a named hand-off tool at the stage boundary and fan out from there.
- **Split before it tangles.** Repeated logic becomes a macro; a stage with two unrelated jobs becomes two containers.
- If the builder or the validator reports too many crossings, change the flow. Do not raise the limit and do not nudge tools by hand to hide it.

### Looking at it

`python scripts/ayx_render.py workflow.yxmd` draws the canvas to an SVG without Designer and prints the counts (crossings, backward lines, overlaps, lines through tools). Crossing connectors are drawn red. Look at the picture before handing a workflow over; the counts catch tangles, the picture catches a layout that is technically clean but hard to read.

The geometry is a model of how Designer draws connectors (curves leaving and entering anchors horizontally, upper anchor first). It has not been compared against Designer on this bank's version, so treat the first test-open as the check on the checker.

### Editing someone else's canvas

Keep their layout. Place a new tool on their grid, level with its main input, and move nothing else: moving tools is noise in a diff. Run the validator in the development profile first to see what was already tangled before your change.

## Naming

| Thing | Pattern | Example |
|---|---|---|
| Workflow | `<domain>_<process>_<verb>_v<major>.yxmd` | `fin_gl_subledger_recon_build_v1.yxmd`, `ops_wire_exceptions_extract_v2.yxmd` |
| Macro | `<verb>_<what>_<kind>_v<major>.yxmc` | `calc_mtd_accrual_batch_v1.yxmc` |
| Analytic app | `<domain>_<process>_app_v<major>.yxwz` | `risk_limit_usage_app_v1.yxwz` |
| Field | `snake_case`, unit or currency last | `bal_usd`, `rate_pct`, `shock_bps`, `as_of_date`, `acct_count` |
| Snowflake column | `UPPER_SNAKE_CASE` as the warehouse defines it | `BAL_USD` |
| User constant | `snake_case` | `as_of_date`, `tolerance_usd` |
| Output file | environment-neutral, no dates or user names | `recon_break_report.csv` |

`<domain>` is the owning function's short code. The Alteryx CoE owns the list; until it publishes one, use an obvious code and keep it consistent within a team, for example `fin` (finance), `trs` (treasury), `risk`, `cred` (credit), `ops` (operations), `fcc` (financial crimes), `cmp` (compliance), `aud` (audit), `mkt` (marketing), `hr`, `reg` (regulatory reporting). Verbs: `build`, `load`, `recon`, `extract`, `calc`.

Field rules:

- No spaces, no punctuation, no camel case.
- A rate held as a percentage ends `_pct`; in basis points `_bps`; a fraction `_rate`.
- Dates end `_date`, timestamps `_ts`, counts `_count`, flags start `is_`.
- Rename at the first Select so every later tool sees clean names.

The major version in the file name changes only when outputs change shape or meaning. Everything else is a Git commit and a change-log line.

## Header Comment (mandatory, P110)

One Comment tool at the top left, outside the containers:

```
WORKFLOW: alm_deposit_rollforward_build_v1
PURPOSE: One or two sentences: what it produces and why.
OWNER: Team and named individual
INPUTS: System, schema, table or file for each input
OUTPUTS: System, schema, table or file for each output
SCHEDULE: Frequency and trigger, or "On demand"
CONTROLS: What is reconciled, the tolerance, and what happens on a break
EUC/MRM ID: Inventory reference, or "Not registered: <reason>"
CHANGE LOG:
  2026-12-01 v1 J. Smith: initial build (ticket ABC-123)
```

All eight labels must be present. `Workflow.header()` writes this block.

## Annotations (P109)

Every tool has an annotation that states intent, not mechanics:

| Good | Bad |
|---|---|
| `Filter: active fixed-rate loans only` | `Filter` |
| `Null rule: null balance becomes 0 (counted, not dropped)` | `Formula (12)` |
| `Join: GL (left) to subledger (right) on gl_account` | `[gl_account] = [gl_account]` |

Start with the tool type so the annotation reads on its own in a log or a diff. Every null replacement, tolerance and exclusion is stated in an annotation.

## Meta Info (P115)

Workflow Configuration → Meta Info: Description and Author are required; Company and a ticket or documentation URL are expected.

## README beside each workflow

```markdown
# <workflow name>

- Purpose:
- Owner / backup:
- EUC or model inventory ID and risk rating:
- Data classification of inputs and outputs (and whether they hold customer or employee data):
- Inputs (system, schema, table, as-of logic):
- Outputs (system, schema, table, consumers):
- Schedule and dependencies:
- Controls (what, tolerance, evidence location):
- Parameters (constants or app questions and their valid values):
- How to run and how to rerun after a failure:
- Known limitations:
- Change log:
```

## Connections, credentials, paths

- DCM connections only. No password, token, key or connection string in a workflow, a constant, a macro or a README. (P101, P102, P105)
- No user-profile paths, drive letters or UNC paths. Use paths relative to the workflow, `%Engine.WorkflowDirectory%`, `%Engine.TempFilePath%`, or a user constant set per environment. (P103, P104)
- In-DB tools reference an approved connection by name. (P105 with `approved_indb_connections`)
- Parameters are user constants in workflows and interface questions in apps and macros. No date literal in an expression or query. (P124)

## Customer and confidential data

Bank-wide use means many workflows touch customer, employee or other confidential data. These rules are a proposal for the data governance and privacy functions to confirm; where the bank's data policy says more, it wins.

- **Carry only what the output needs.** The first Select after an input drops every field the workflow does not use, and identifiers first: names, tax IDs, account and card numbers, dates of birth, addresses, phone numbers and emails. `*Unknown` off keeps new upstream columns from flowing through.
- **Prefer a key to an identifier.** Join and report on an internal key; bring the name or account number back only at the final step, and only if the consumer needs it. Mask or truncate where a partial value does the job.
- **Aggregate before data leaves the warehouse.** In-DB first, and stream out totals, not records, wherever that answers the question.
- **Nothing personal in the workflow's own text.** No customer or employee values in annotations, the header, the README, file names, user constants, Test names or Message expressions. A Message goes to the log: report a count or a non-personal key.
- **Outputs go to approved places.** Customer-level output is written to an access-controlled table or share. No extracts to a local drive, and no Browse left holding records in a shared file.
- **Say what the data is.** The README records the classification of inputs and outputs. The header's INPUTS and OUTPUTS lines name the system of record.
- **Examples, tests, templates and anything shown to an AI assistant use synthetic data.** Describe real data by its field names, types and volumes.
- **Decisions about customers.** A workflow whose output drives credit, pricing, eligibility or marketing selection goes to Compliance before it is built, whatever tool it is built in.

## Tools

| Tool | Rule | Check |
|---|---|---|
| Run Command | Prohibited | P106 |
| Python, R | Written approval per workflow; state the gap no native tool fills | P107 |
| Download | Written approval; internal endpoints only | P107 |
| Browse, Browse In-DB | Development only | P108 |
| Email, connectors to external services | Approval | not checked |
| Data Cleansing / Data Cleanse Pro | Allowed for whitespace and case. Null replacement on money fields is done with an explicit Formula instead, so the rule is visible. | not checked |
| Dynamic Input, Dynamic Rename | Allowed; the output schema must be pinned by a Select | not checked |
| Tools not in `tool-catalog.md` | Not generated. Build by hand in Designer and save a golden template. | S007 |

Native tools first: a calculation that Formula, Summarize and Join can express is never written in Python.

## Data quality

- A Select directly after every input: explicit types and sizes, renames, unused fields dropped, `*Unknown` off. (P116, P117)
- Money is FixedDecimal, rates are Double, dates are Date, keys are strings. See `data-types.md`.
- Nulls are handled explicitly before arithmetic, and the rule is written down.
- Sort before any tool whose result depends on row order (Multi-Row Formula, Unique, Sample, output files). AMP does not preserve order.
- Union by name with error on mismatch, and a set output order. (P119)
- Both unmatched Join outputs go somewhere: a control, a break report, or a counted exclusion. (P120)
- Append Fields stays on "error on multiple records" unless the Source is a proven single row. (P121)
- Strings are sized deliberately. (P118)

## Controls (P111, P113)

- A `04 Controls & Recon` container with at least one Test or Message tool.
- Record counts and sums of key measures reconciled from input to output, with a stated tolerance.
- A control-log row written on every run.
- Cancel Running Workflow on Error is on, so a failed Test stops the run before outputs are trusted.

Patterns are in `controls-and-reconciliation.md`.

## Performance

- Snowflake data is processed In-DB; stream out only what must be in memory. See `snowflake-indb.md`.
- Filter and drop columns as early as possible.
- One Formula tool with several expressions, not a chain of Formula tools.
- Aggregate before joining when the join would multiply rows.
- No caching or record limits left on in a committed workflow.
- Bulk load for anything beyond a few rows into Snowflake.

## Reuse

- Logic used in more than one workflow (day-count conventions, GL mapping, the control-log writer) lives in a certified macro in the shared, versioned macro library.
- Reference macros by relative path from the workflow, or from the Designer macro search path. Never by an absolute path.
- Search the library before building. If the Alteryx One asset-discovery skill is installed, use it.
- Standard macro for repeated logic; batch macro for "once per group or per file"; iterative macro only when a calculation must converge, and then with an iteration cap.

## Build profiles

| Setting | Development | Production |
|---|---|---|
| Cancel Running Workflow on Error | off | on |
| Disable All Browse Tools | off | on |
| Stop on conversion-error limit | off | on |
| Browse tools | allowed | not allowed |
| Documentation and control rules | warnings | errors |

`Workflow(profile="development")` and `ayx_validate.py --profile development` give the left column. Only production builds are committed to the release branch.
