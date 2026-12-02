---
name: alteryx-bank-standards
description: Build, edit, review and validate Alteryx Designer workflows, macros and analytic apps (.yxmd, .yxmc, .yxwz) to bank standards, for any team in the bank. Works with no connection to Alteryx - it writes and checks the workflow file itself, and a person opens it in Designer. Use when the user mentions Alteryx, Alteryx Designer, a .yxmd / .yxmc / .yxwz file, workflow XML, a macro, a batch macro, an analytic app, In-DB or In-Database tools, DCM connections, or asks to generate, convert, lint, tidy, diff, document, review or reconcile an Alteryx workflow - for example data prep, reconciliations, regulatory or management reporting, risk, finance, operations, compliance or audit analytics. Enforces DCM-only connections, control totals, containers, annotations, a readable left-to-right canvas, customer-data handling and governance, using a verified tool catalog, a builder and a validator.
---

# Alteryx workflows to bank standards

This skill produces Alteryx workflows that a second analyst can review and a risk function can accept: parameterized, documented, reconciled, easy to follow on the canvas, with no credentials or unnecessary customer data in the file. It is for every team in the bank that builds in Alteryx. The examples happen to use finance data; the patterns (typed inputs, reconciliation, In-DB, batch macro, app) are the same in any function.

**It works alone.** Assume there is no connection from this session to Alteryx: no MCP server, no Engine, no Designer. Permissioning usually rules them out. The skill writes the workflow file, checks it statically, draws the canvas, and hands it to a person who opens it in Designer. Nothing here depends on Alteryx's own `alteryx-designer` plugin; if that plugin and its tools happen to be present they can be used (section 2), but never wait for them or ask for them.

**Status of the evidence.** Tool shapes come from 554 Designer-saved files and Alteryx documentation, not from this bank's Designer. Nothing in this package has been run by the Alteryx Engine. Treat every generated file as a draft until a person has opened, run and re-saved it in Designer. `references/SOURCES.md` lists what is verified and what is not.

## 1. Should this be in Alteryx at all?

Decide before building, and say which way you decided.

| Situation | Build it in |
|---|---|
| Sources and target are all Snowflake tables, logic is stable, volume is large, output feeds regulatory, financial or Board reporting | Tested SQL: dbt or Snowflake tasks. Offer Alteryx only for the reconciliation and packaging around it. |
| Analyst-owned prep that changes often; reconciliations; mixing Snowflake with files; one-off analysis; assembling a recurring report pack | Alteryx, In-DB for the Snowflake parts |
| Needs statistics, optimisation or simulation beyond native tools | Python in the approved environment, or the model platform. Not a Python tool inside Alteryx without approval. |
| Estimates or scores something using fitted parameters or theory (credit, fraud, AML, pricing, behavioural assumptions) | It may be a model. Stop and raise classification with model risk first (`references/governance-checklist.md`). |
| Drives a decision about a customer (credit, pricing, eligibility, marketing selection) | Raise with Compliance before building. |
| A certified macro or workflow already does it | Reuse it. Ask the user what exists; you cannot search Alteryx Server from here. |

## 2. How the work gets done

**Default: the file path.** You cannot run, open or query Alteryx. So:

1. Build the workflow file with `scripts/ayx_build.py`. Never concatenate XML strings.
2. Check it with `scripts/ayx_validate.py` and look at it with `scripts/ayx_render.py`.
3. Hand it to the user with exact test-open steps. **The user is the engine.** Ask them to send back what Designer showed.
4. Fix from what comes back, by tool ID, and repeat.

What to ask the user to send back after the test-open:

- the Results window messages (errors, warnings, conversion errors), copied as text. They carry the tool name and ToolID, for example `Formula (9): Parse Error at char(12)…`;
- whether any tool showed a red or yellow marker before running, and which;
- the file as re-saved by Designer, so you can run `ayx_semantic_diff.py` against what you generated and learn what Designer changed;
- row counts or totals for the outputs, to compare with expected results. Never the customer-level data itself.

Do not guess at a run you have not seen. If the user has not opened the file yet, the status is "validated, not run".

**Only if they are already there.** If this session really has Alteryx tools (names starting `alteryx_local__`, `designer_local__` or `designer__`) or a reachable `AlteryxEngineCmd.exe`, you may use them to run and inspect, and every standard here still applies. Do not ask the user to install, enable or request access to any of them, and do not make a plan that depends on them. Check for the tools by looking at what the session exposes, not by assuming.

## 3. Setup

```bash
python -m pip install lxml pytest
```

Site settings live in `scripts/site_profile.json`. Confirm them with the user before the first build and do not guess:

| Setting | Meaning | Default |
|---|---|---|
| `target_yxmd_ver` | Installed Designer version; generated `yxmdVer` | `2025.1` |
| `approved_indb_connections` | In-DB connection names the validator accepts | empty: any name passes |
| `allow_plugins` | Plugins approved beyond the catalog (for example Python after written approval) | empty |

If `./golden_templates/` exists at the repository root, it outranks every reference here: run `python scripts/ayx_harvest.py golden_templates/` first, read the differences from the catalog, and prefer the templates' shapes. If it does not, point the user to `GOLDEN_TEMPLATE_REQUEST.md`.

## 4. The build loop

Do every step. A workflow is "done" only when a clean Designer run has come back in step 6. Until then say "validated, not run".

1. **Plan.** Write down purpose, owner, inputs (system, table, as-of logic), outputs, parameters, controls and tolerance. List the tools in order, by stage. Ask for anything missing; do not invent table names, connection names or business rules.
2. **Check every tool against the catalog.** `references/tool-catalog.md`, or `python scripts/ayx_catalog.py --tool <key>`. If a tool or option is not there, or is marked UNVERIFIED, stop and ask for a golden template. Offer a verified alternative if one exists.
3. **Assemble** with `ayx_build.py` (section 6). Start from the closest example in `references/examples/`.
4. **Validate.** `python scripts/ayx_validate.py <file>`. Show the user the full report. Fix every error. Fix or explain every warning.
   Then **look at the canvas**: `python scripts/ayx_render.py <file>` writes an SVG and prints the tangle counts. If you can view images, view it. A flow that is hard to follow in the picture gets rewired before it goes to the user, even if the counts pass.
5. **Hand over for the test-open.** This is the run. Give the user the file and these steps: open in Designer; note any red or yellow markers before running; run; copy the Results window messages; compare outputs with the expected results; break one input value to see the control fail, then undo; save from Designer; send back the messages and the saved file. See `references/validation.md`.
6. **Close the loop.** When the messages and the saved file come back: fix each message at its ToolID, run `ayx_validate.py` on the saved file and `ayx_semantic_diff.py` between your file and theirs, and record anything Designer rewrote (that is a catalog correction). Repeat from step 4 until a run is clean. Then the saved file is the one that gets committed.
7. **Document.** README beside the workflow (template in `references/bank-standards.md`), change-log line in the header, validator report attached to the change ticket.

In every hand-over message state: which checks were actually done (static validation, canvas render, Designer run or not), what you need back from the user, and every UNVERIFIED item the build touched.

## 5. Hard rules

Refuse or stop rather than break these. The validator rule is in brackets.

**Credentials and paths**

- Never write a password, token, key or connection string into a workflow, macro, constant, README or example. DCM connections only; In-DB tools reference an approved connection by name. [P101, P102, P105]
- Never ask the user to paste a credential into the chat. If one appears, do not repeat or store it; tell them to rotate it.
- Never use a user-profile, drive-letter or UNC path. Use paths relative to the workflow, `%Engine.WorkflowDirectory%`, or a user constant. [P103, P104]
- Parameters (as-of date, scenario, schema, tolerance) are user constants or interface questions, never literals in an expression. [P124]
- Only constrained answers (dates, enumerations, constants) may be substituted into SQL, paths or expressions. Never a free-text answer.

**Tools**

- Native Designer tools first. Run Command is never generated. Python, R and Download need the user's written approval and a stated gap that native tools cannot fill; the builder will not emit them. [P106, P107]
- Never invent a plugin string, anchor name, engine entry point, Configuration element or option value. Not in the catalog or a golden template means stop and request a template. [S007, S008, S011, P122]
- Snowflake-resident data is processed In-DB. Stream out only what must be in memory. Writes from memory use the bulk loader. Never `SELECT *`. [P123]

**Readable canvas: no spaghetti**

- Flow runs left to right only; stages in order; data never flows back to an earlier stage. [L301, L306]
- No connector through another tool, no overlapping tools, and at most 2 crossings plus 1 per 20 connections. [L304, L302, L303]
- Main flow in one lane; the controls container in its own lane underneath; tools on one grid, each level with its main input.
- Wire it so it can be drawn cleanly: upper stream into the upper anchor, parallel inputs listed in the order they are consumed, control totals tapped next to their source and appended in arrival order, small fan-out. Details in `references/bank-standards.md`, "Readable canvas".
- When the builder refuses to save or the validator reports L303/L304, change the flow (reorder, split a stage, move repeated logic to a macro). Never raise the limit, pass `allow_tangled`, or hand-nudge positions to get a file through.
- When you edit an existing file by hand you place tools yourself: use the same grid (156 across, 120 down), put each tool level with its main input, then validate and render.

**Every workflow has**

- Horizontal layout; one Tool Container per stage (`01 Inputs` … `05 Outputs`); every tool in a container. [P114, P112]
- The header Comment with all eight labels. [P110]
- An intent annotation on every tool. [P109]
- Meta Info Description and Author. [P115]
- A Select directly after each input: explicit types and sizes, `*Unknown` off. [P116, P117]
- Explicit null handling before arithmetic, with the rule in the annotation.
- Control totals (counts and key sums, input vs output vs excluded) checked by a Test, explained by a Message, and written to a control log. [P111]
- Both unmatched Join outputs wired to something. [P120]
- Production profile: Cancel Running Workflow on Error on, Browse tools off. [P113, P108]

**Customer and confidential data**

- Synthetic data only in examples, tests and templates. Never request, embed or echo real customer, account, employee or position data. Ask for field names, types and row counts instead. If the user pastes real records, work with their structure, do not repeat the values, and tell them not to commit it.
- Carry only the fields the output needs. Drop identifiers (names, tax IDs, account and card numbers, dates of birth, addresses, contact details) at the first Select unless the output genuinely requires them.
- No customer or employee identifiers in annotations, the header, the README, file names, Test names or Message text. Messages go to logs: report a count or a key that is not personal, never a name or account number. [P125 for Message text]
- Customer-level output goes only to an approved, access-controlled location. No local CSV or Excel extracts of customer-level data unless the user confirms that is approved.
- Details in `references/bank-standards.md`, "Customer and confidential data".

**Honesty**

- A file that has only passed the static validator is "validated, not run". Say so.
- When Designer and this skill disagree, Designer is right. Ask for the saved file and update the catalog.

## 6. Building with `ayx_build.py`

```python
import sys
sys.path.insert(0, "skills/alteryx-bank-standards/scripts")
from ayx_build import Workflow, cfg

wf = Workflow("fin_demo_build_v1", description="…", author="…", company="…")   # kind="workflow" | "macro" | "app"
wf.constant("tolerance_usd", "0.01", numeric=True)
wf.header(purpose="…", owner="…", inputs="…", outputs="…", schedule="…",
          controls="…", euc_id="…", change_log=["2026-12-01 v1 initial build"])

c1 = wf.container("01 Inputs", "input")            # styles: input, prep, logic, control, output
src = c1.add("text_input", cfg.text_input(["acct_id", "bal_usd"], [["A1", "100.00"]]), note="Input: sample balances")
typed = c1.add("select", cfg.select([("acct_id", "V_String", 20), ("bal_usd", "FixedDecimal", "19.2")]), note="Select: explicit types")
wf.connect(src, typed)                               # single anchors are implied
# wf.connect(flt, nxt, "True")                       # name the origin anchor when there are several
# wf.connect(a, join, dest_anchor="Left")            # and the destination anchor
wf.save("workflows/fin_demo_build_v1.yxmd")
```

That fragment stops after the inputs. A complete workflow continues through the logic, controls and output stages; `references/examples/a_control_totals/` is the full version and `references/examples/build_examples.py` is the code that built it.

What the builder does for you: unique ToolIDs, XML escaping, AMP flags, production run settings, named connections for Union and Test, Union output order, `RuntimeProperties` for macros and apps, and the layout. Layout means: a column per step so every line points right, stages left to right with the controls lane underneath, rows chosen to keep lines straight and uncrossed, container boxes sized to fit. You never set a position. Create containers in flow order and add tools to the stage where their inputs are ready.

What it refuses: a canvas that would be hard to follow (too many crossings, a line through a tool, a backward line), a connection from a later stage to an earlier one, unknown tools and anchors, unverified option values (pass `force=True` only after harvesting the value), absolute paths, anything that looks like a connection string or secret, tools without annotations, AMP-only tools without AMP, In-DB tools inside a Control Container, a workflow without the header.

`cfg` builders: `text_input`, `input_file`, `output_file` (CSV and YXDB only), `select`, `filter`, `formula`, `multi_row_formula`, `sort`, `unique`, `sample`, `record_id`, `join`, `union`, `append_fields`, `summarize`, `cross_tab`, `transpose`, `test`, `message`, `expect_equal`, `macro_input`, `macro_output`, `connect_indb`, `select_indb`, `formula_indb`, `join_indb`, `summarize_indb`, `union_indb`, `stream_in`, `stream_out`, `write_indb`.

Macros and apps: `wf.question(kind, name, description, default, values)` for `control_param`, `date`, `drop_down`, `text_box`; `wf.action(question, target, destination, replace_text)`; `wf.add_macro(path, inputs, outputs, note, values)` to call a macro. Reference answers as `%Question.<name>%`.

The builder emits no cached field metadata. Designer rebuilds it on open, which is why re-saving from Designer is part of the loop.

**Editing an existing workflow.** Do not rebuild a person's workflow with the builder. Make the smallest XML edit with lxml, preserve everything unrelated (IDs, positions, metadata, engine flags), follow the checklist at the end of `references/xml-anatomy.md`, then validate with `--structure-only` first and the full profile second. Use `ayx_semantic_diff.py` to show exactly what changed.

**Reviewing a workflow.** Run `ayx_validate.py --json`, read the XML, and report against `references/governance-checklist.md` section 6. Report findings by tool ID and annotation.

## 7. Scripts

| Script | Use |
|---|---|
| `scripts/ayx_build.py` | Build workflows, macros and apps from verified parts |
| `scripts/ayx_validate.py` | Static validation: structure and bank policy. `--profile development`, `--structure-only`, `--json`, `--strict` |
| `scripts/ayx_render.py` | Draw the canvas to SVG without Designer and print tangle counts (crossings in red) |
| `scripts/ayx_layout.py` | Canvas geometry shared by the builder, validator and renderer |
| `scripts/ayx_semantic_diff.py` | Diff two files ignoring layout and cached metadata; `--textconv` for `git diff` |
| `scripts/ayx_harvest.py` | Extract tool evidence (engine, anchors, option values, shapes) from Designer-saved files and list differences from the catalog |
| `scripts/ayx_catalog.py` | Look up a tool (`--tool summarize`); regenerate `tool-catalog.md` (`--markdown`) |
| `scripts/run_engine.ps1` | Rarely usable: runs `AlteryxEngineCmd.exe` on Windows where an Engine API licence and access exist. Untested. |
| `scripts/catalog.json` | Source of truth for tools: plugin, engine, anchors, template, evidence, status |
| `scripts/site_profile.json` | Site settings |
| `references/examples/build_examples.py` | Regenerates the five examples and their expected outputs |
| `tests/` | `python -m pytest skills/alteryx-bank-standards/tests` |

After changing `catalog.json`: regenerate `tool-catalog.md`, rebuild the examples, run the tests.

## 8. References

Read the one you need; do not load them all.

| File | Read it when |
|---|---|
| `references/tool-catalog.md` | Before using any tool: plugin, engine, anchors, Configuration template, AMP notes, common mistakes, verification status |
| `references/xml-anatomy.md` | Writing or editing XML directly; macros and apps; `RuntimeProperties`; metadata; escaping |
| `references/expression-language.md` | Writing any Formula, Filter, Test or Message expression |
| `references/data-types.md` | Choosing types and sizes; money; Select and `*Unknown` |
| `references/snowflake-indb.md` | Anything touching Snowflake: In-DB patterns, writes, bulk load, connections |
| `references/controls-and-reconciliation.md` | Designing control totals, Test and Message, the control log, sequencing |
| `references/bank-standards.md` | Readable-canvas rules and clean wiring, naming, header and README templates, restricted tools, build profiles |
| `references/governance-checklist.md` | Classification (model, model input, EUC), DCM and environments, lifecycle, peer review, certification, evidence |
| `references/validation.md` | The five validation steps, every rule ID, Engine exit codes, test-open procedure, the breakage table |
| `references/SOURCES.md` | Where a fact came from; what is still UNVERIFIED; corrections to earlier assumptions |
| `HANDOFF.md` | Briefing for any other AI model or agent: how to use this package with whatever tooling it has, what state it is in, how to keep it correct |
| `references/examples/` | A complete pattern to start from (below) |

| Example | Pattern |
|---|---|
| `a_control_totals/` | Text Input → Select → Formula → Filter → Summarize → Output with control totals. Start here for file-based work. |
| `b_gl_subledger_recon/` | GL to subledger reconciliation: Join with all three outputs, break report, tolerance constant |
| `c_snowflake_rollforward/` | Snowflake In-DB rollforward by segment, In-DB write, stream-out controls, audit log through Data Stream In |
| `d_batch_macro/` | Batch macro (Control Parameter → Action → Filter) and its calling workflow |
| `e_analytic_app/` | Analytic app with Date and Drop Down questions used through `%Question.…%` |

## 9. The mistakes this skill exists to prevent

| Mistake | Right answer |
|---|---|
| `AlteryxBasePluginsGui.Summarize.Summarize` | `AlteryxSpatialPluginsGui.Summarize.Summarize`, engine `AlteryxSpatialPluginsEngine.dll` |
| Filter output `Output` | `True` and `False` |
| Unique output `Duplicate` | `Unique` and `Duplicates` |
| Join outputs `Inner` / `LeftOuter` | `Join`, `Left`, `Right`; inputs `Left`, `Right` |
| Join In-DB with unmatched outputs | One `Output`; use a full outer join and `COALESCE` |
| Append Fields inputs `Left` / `Right` | `Targets` and `Source` |
| Union inputs `Input1`, `Input2` | All `Input`, told apart by `name="#1"`, `"#2"` on the connection |
| Comment plugin confused with the Text Box question | Comment is `AlteryxGuiToolkit.TextBox.TextBox`; the question is `…Questions.TextBox.QuestionTextBox` |
| Drop Down question type `DropDown` | `ListBox` in `RuntimeProperties` |
| Data Cleanse Pro entry point `AlteryxDataCleansePro` | `AlteryxDataCleanse` |
| Macro call anchors `Input` / `Output` | The macro's Macro Input / Output `<Name>` values; `Control` for the batch control stream |
| `Round(x, 2)` for two decimals | `Round(x, 0.01)`: the second argument is a multiple |
| `[a] OR [b] AND [c]` read as SQL | `AND` and `OR` have equal precedence, left to right. Parenthesise. |
| `Switch(v, case, result, …, default)` | The default is the second argument |
| Hand-written `&` or `<` in an expression | Let lxml escape; do not pre-escape |
| Emitting guessed `RecordInfo` metadata | Omit it; Designer rebuilds it |
| `yxmdVer` newer than the installed Designer | Set `target_yxmd_ver` |
| A fresh total wired into Append Fields `Source` while the running row takes `Targets` | Upper stream into the upper anchor: fresh total to `Targets`, running row to `Source` |
| Fixing a tangled canvas by dragging tools around | Rewire: reorder inputs, tap near the source, split the stage |
| "Disable All Tools that Write Output" as a dry run for In-DB | It does not cover In-DB writes; disable the outputs container |
| `odbc:DSN=…;PWD=…` in `<File>` or `<Connection>` | A DCM connection, or an approved In-DB connection name |
