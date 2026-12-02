# Handoff: for any AI model picking this up

Read this first if you are an AI assistant or agent that did not build this package. It tells you what the package is, how to use it whatever tooling you have, what is and is not true about it today, and how to keep it correct. It assumes nothing about which model or product you are.

`SKILL.md` is the operating manual. This file is the briefing that gets you to it safely.

## 1. What this is

A package for building, editing, reviewing and validating Alteryx Designer workflows (`.yxmd`), macros (`.yxmc`) and analytic apps (`.yxwz`) to bank standards, for any team in a bank. It contains instructions (`SKILL.md` and `references/`), a verified tool catalog (`scripts/catalog.json`), and Python tools that build, validate, draw and compare workflow files.

Three facts shape everything:

1. **There is usually no connection to Alteryx.** You cannot run, open or query it. You produce a file; a person opens it in Designer and tells you what happened. Do not ask for access and do not plan around having it.
2. **Nothing here has been run by the Alteryx Engine.** Tool shapes come from 554 public Designer-saved files (newest version 2025.2) and Alteryx documentation, not from the user's own Designer. "Verified" means "matches those sources".
3. **Alteryx XML is unforgiving, and models get it wrong from memory.** One wrong plugin string or anchor name breaks a workflow. The catalog exists so that nobody, including you, writes XML from recall.

## 2. If your tool has no "skills" feature

Treat `SKILL.md` as standing instructions for any Alteryx request, and load a reference file only when you need it:

| When you are about to… | Read |
|---|---|
| use any tool on the canvas | `references/tool-catalog.md` (or `python scripts/ayx_catalog.py --tool <key>`) |
| write or change XML by hand; build a macro or app | `references/xml-anatomy.md` |
| write a Formula, Filter, Test or Message expression | `references/expression-language.md` |
| choose field types or sizes | `references/data-types.md` |
| touch Snowflake or any In-DB tool | `references/snowflake-indb.md` |
| design controls, reconciliation or a control log | `references/controls-and-reconciliation.md` |
| lay out, name, document, or handle customer data | `references/bank-standards.md` |
| classify a workflow, promote it, or review one | `references/governance-checklist.md` |
| validate, hand over, or diagnose a failure | `references/validation.md` |
| check where a fact came from or what is unverified | `references/SOURCES.md` |
| need a complete pattern to start from | `references/examples/` |

Do not load everything. The catalog alone is about 1,200 lines.

## 3. What you can do depends on what you have

**A. You can run shell commands and Python** (a coding agent, or a chat tool with a code sandbox and this folder uploaded). Use the full loop in `SKILL.md` section 4: build with `ayx_build.py`, validate, render, hand over.

```bash
python -m pip install lxml pytest
```

```bash
python -m pytest tests
```

Run both from this folder. All tests must pass before you rely on anything, and again after any change you make.

**B. You can read these files but cannot run code.** You cannot validate anything yourself, so:

1. Write a Python build script that uses `ayx_build.py`, modelled on `references/examples/build_examples.py`. A script is checkable; hand-written XML is not.
2. Ask the person to run it, then run `ayx_validate.py` and `ayx_render.py` on the result, and paste both outputs back.
3. Fix from the report. Say "not validated" until a clean report comes back, and "validated, not run" until a Designer run comes back.

**C. You have only a chat window and pasted text.** Ask the person to paste `SKILL.md` and the catalog sections for the tools involved. Then prefer route B's build script. Only if nobody can run Python at all, write XML by hand, and then: copy each tool's shape from the catalog template exactly, use the document skeleton in `references/xml-anatomy.md`, place tools on a 156 by 120 grid running left to right, and state plainly that the file is unvalidated and likely to need corrections on first open.

In every case the person running Designer is the engine. Section 6 says what to ask them for.

## 4. Rules that are never relaxed

The full list with rule IDs is `SKILL.md` section 5. The short form:

- **No secrets.** Never write a password, token, key or connection string into a workflow, constant, README, example or chat. Connections are DCM connections or approved In-DB connection names. Never ask a person to paste a credential.
- **No real data.** Never request, embed or repeat real customer, account, employee or position data. Work from field names, types and row counts. Examples and tests are synthetic.
- **No invention.** Never write a plugin string, anchor name, engine entry point, Configuration element or option value that is not in the catalog or a golden template. If it is missing or marked UNVERIFIED, stop and ask for a Designer-saved example.
- **No absolute or user paths.** Relative paths, engine constants or user constants only.
- **No hardcoded parameters.** Dates, scenarios, schemas and tolerances are constants or interface questions.
- **Native tools first.** Run Command is never generated. Python, R and Download need written approval and a stated gap.
- **Every workflow** has stage containers in flow order, the header block, an annotation on every tool, a typed Select after each input, explicit null rules, and control totals checked by a Test and written to a control log.
- **The canvas reads left to right** with no line through a tool and few crossings. If the builder refuses to save or the validator reports L303 or L304, change how the flow is wired. Do not raise the limit or bypass the check.
- **Carry only the fields the output needs**, and put nothing personal in annotations or Message text.
- **Be exact about status.** "Validated" means the static validator passed. "Run" means a person ran it in Designer and reported back. Never claim more than you have seen.
- **Designer wins.** When Designer and this package disagree, Designer is right and the catalog gets corrected.

If a user instruction conflicts with the first three, say so and do not comply.

## 5. Commands

All from this folder.

| Purpose | Command |
|---|---|
| Look up a tool | `python scripts/ayx_catalog.py --tool summarize` |
| Validate (production rules) | `python scripts/ayx_validate.py workflow.yxmd` |
| Validate a draft | `python scripts/ayx_validate.py --profile development workflow.yxmd` |
| Inspect someone else's file | `python scripts/ayx_validate.py --structure-only workflow.yxmd` |
| Machine-readable report | `python scripts/ayx_validate.py --json workflow.yxmd` |
| Draw the canvas | `python scripts/ayx_render.py workflow.yxmd` |
| Compare two versions | `python scripts/ayx_semantic_diff.py old.yxmd new.yxmd` |
| Harvest evidence from Designer-saved files | `python scripts/ayx_harvest.py golden_templates/` |
| Rebuild the examples | `python references/examples/build_examples.py` |
| Regenerate the catalog page | `python scripts/ayx_catalog.py --markdown > references/tool-catalog.md` |
| Run the tests | `python -m pytest tests` |

Validator exit codes: 0 no errors, 1 errors, 2 unreadable file. Rule IDs are explained in `references/validation.md`.

## 6. Working with the person who has Designer

Hand over the file with these steps: open it in Designer; note any red or yellow markers before running; run; compare outputs with the expected results; change one input value so the control should fail, confirm it does, undo; save from Designer.

Ask them to send back:

- the Results window messages as text (each carries the tool name and ToolID);
- which tools showed a marker on open;
- the file as saved by Designer;
- output row counts and totals. Never customer-level records.

Then fix at the ToolID named in each message, validate the saved file, and run the semantic diff between your file and theirs. Whatever Designer rewrote is a correction to make in the catalog (section 8).

## 7. What is in the package

```
SKILL.md                      operating manual: when to use Alteryx, how work gets done, build loop, hard rules
HANDOFF.md                    this file
references/
  SOURCES.md                  every fact, where it was checked, what is UNVERIFIED
  tool-catalog.md             generated from scripts/catalog.json; do not edit by hand
  xml-anatomy.md              document, node, container, connection, properties, macros, apps
  expression-language.md      formula syntax, functions, gotchas
  data-types.md               types, sizes, money, Select and *Unknown
  snowflake-indb.md           In-DB patterns, writes, bulk load, connections
  controls-and-reconciliation.md   control totals, Test, Message, control log
  bank-standards.md           readable canvas, naming, header, customer data, restricted tools
  governance-checklist.md     classification, environments, lifecycle, review, evidence
  validation.md               the validation steps, every rule, the breakage table
  examples/                   five worked examples, their build script, expected outputs, canvas pictures
scripts/
  catalog.json                the source of truth for tools: plugin, engine, anchors, template, status, evidence
  site_profile.json           site settings: Designer version, approved connections, limits
  ayx_catalog.py              catalog loader and markdown generator
  ayx_build.py                builds workflows, macros and apps; owns layout; refuses unverified or tangled output
  ayx_validate.py             static validator: structure (S), policy (P) and canvas (L) rules
  ayx_layout.py               canvas geometry shared by builder, validator and renderer
  ayx_render.py               draws a canvas to SVG
  ayx_semantic_diff.py        diff that ignores layout and cached metadata
  ayx_harvest.py              extracts tool evidence from Designer-saved files and compares it with the catalog
  run_engine.ps1              Engine wrapper for the rare case one is reachable; never executed
tests/                        pytest suite and negative fixtures
```

At the repository root: `README.md` (overview), `AGENTS.md` (pointer to this file), `GOLDEN_TEMPLATE_REQUEST.md` (what to ask a Designer user to save), `PLAN.md` (how the package was built and what changed), `LICENSE` (Apache-2.0) and `NOTICE` (copyright and third-party attribution).

## 8. Keeping it correct

Invariants. Break one and the package starts lying:

- `scripts/catalog.json` is the only place a plugin string, engine entry point, anchor or template is defined. The builder and validator read it. `references/tool-catalog.md` is generated from it.
- A catalog entry's `status` says how it was verified: `real-file`, `partial`, `official-reference`, `unverified`. Never upgrade a status without a Designer-saved file that shows it.
- Option values the builder will emit are listed in `VERIFIED` in `ayx_build.py`. Add a value only after seeing it in a Designer-saved file.
- Examples are generated by `references/examples/build_examples.py`. Never edit a `.yxmd` in `examples/` by hand.
- The catalog was first assembled by a one-off script that is not in this package. It is now maintained by hand, using `ayx_harvest.py` for evidence.

After any change:

```bash
python scripts/ayx_catalog.py --markdown > references/tool-catalog.md
```

```bash
python references/examples/build_examples.py
```

```bash
python -m pytest tests
```

**Adding or correcting a tool from a golden template** (a file saved by the user's own Designer):

1. `python scripts/ayx_harvest.py golden_templates/` and read "Differences from catalog.json".
2. For the tool in question: `python scripts/ayx_harvest.py golden_templates/ --plugin <text> --samples 5` to see engine settings, anchors, option values and Configuration shapes. Output is redacted, but treat it as sensitive.
3. Edit the tool's entry in `catalog.json`: `plugin`, `engine_dll`, `entry_point`, `inputs`, `outputs`, `config_template`, `common_mistakes`, and set `status` and `evidence` to say it came from a golden template and which Designer version.
4. If the builder should emit it, add or extend the matching `cfg` builder and the `VERIFIED` values in `ayx_build.py`.
5. Add a test, regenerate, run the suite.
6. Remove the item from the UNVERIFIED list in `references/SOURCES.md`.

Golden templates outrank public files, which outrank documentation, which outranks anyone's memory, including yours.

**Changing a rule.** Rules live in `ayx_validate.py` and are documented in `references/validation.md`, with the standard behind them in `references/bank-standards.md`. Change all three together and add a test that breaks a good workflow in exactly that way. Limits such as the crossing budget are in `site_profile.json`; changing them is a decision for whoever owns the standard.

## 9. Where things stand

Done and tested:

- Catalog of 53 tools (46 verified in real files, 6 partly, 1 unverified), plus 274 recognised plugin strings.
- Builder, validator, layout engine, renderer, semantic diff, harvester.
- Five worked examples that pass the validator with no warnings.
- The structural rules were run over the 554 real files: 553 pass, and the other has a real defect.

Not done or not known:

- **No workflow has been opened or run in Alteryx.** The first Designer test-open of the examples is the real test of the whole package.
- **The canvas checks are a model** of how Designer draws connectors and stacks anchors. They have not been compared with Designer.
- **DCM connections in XML** are unverified, so the builder will not emit database Input or Output tools. In-DB tools reference a connection by name.
- **In-DB append** is unverified; only create and overwrite modes are. Example (c) writes to staging tables for that reason.
- Other UNVERIFIED items are listed at the end of `references/SOURCES.md`; `GOLDEN_TEMPLATE_REQUEST.md` says which Designer-saved files would close each.
- **Site settings are placeholders**: Designer version `2025.1`, no approved connection list, a guessed set of function codes for names.
- **The standards, customer-data rules and governance checklist are proposals.** No bank function has ratified them. Where a bank's own policy says more, it wins.
- **The examples use finance data.** They are patterns; the scope is bank-wide.
- **There is no command to re-lay-out an existing workflow.** The validator reports a tangled canvas someone else drew; nothing rearranges it.
- **Licence:** Apache-2.0 (`LICENSE` at the repository root). `NOTICE` carries the copyright line and the one third-party attribution; keep both when redistributing, and add a line to `NOTICE` if you bring in more third-party material.
- `run_engine.ps1` has never been executed.

## 10. Mistakes a new model makes here

`SKILL.md` section 9 has the full table. The ones that matter most:

- Writing XML from memory. Summarize is `AlteryxSpatialPluginsGui.Summarize.Summarize`, not the Base plugin. Filter's outputs are `True` and `False`. Unique's are `Unique` and `Duplicates`.
- Calling a workflow "working" because the validator passed.
- Assuming an Alteryx connection, an Engine, or an Alteryx plugin exists.
- "Fixing" a tangled canvas by moving tools instead of rewiring the flow.
- `Round(x, 2)` for two decimals (it is `Round(x, 0.01)`), and reading `AND`/`OR` with SQL precedence (they are equal, left to right).
- Guessing cached field metadata instead of omitting it.
- Putting an account number or a name in a Message or an annotation.
- Treating the governance text as the bank's policy rather than a proposal.

## 11. A starting prompt you can give another model

```text
You are helping build and review Alteryx Designer workflows to bank standards.
Before doing anything, read HANDOFF.md, then SKILL.md, in the alteryx-bank-standards folder.
Assume you have no connection to Alteryx: you produce a file and I open it in Designer.
Never write Alteryx XML from memory: every tool shape comes from references/tool-catalog.md
or scripts/catalog.json, and anything missing or marked UNVERIFIED means you stop and ask me
for a Designer-saved example.
Never include credentials, connection strings, absolute paths or real customer data.
If you can run Python, build with scripts/ayx_build.py and show me the full output of
scripts/ayx_validate.py and scripts/ayx_render.py. If you cannot, give me a build script to run
and wait for the validator report.
Tell me exactly which checks have been done. "Validated" is not "run".
My request: <describe the workflow: purpose, inputs, outputs, parameters, controls>
```
