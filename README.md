# Alteryx workflows to bank standards: an agent skill

An agent skill for building, reviewing and validating Alteryx Designer workflows (`.yxmd`, `.yxmc`, `.yxwz`) to bank standards, for any team in the bank. It works with no connection to Alteryx: it writes and checks the workflow file, and a person opens it in Designer.

**Status: draft, never run in Alteryx.** It was built on a machine without Designer. Tool shapes come from 554 public Designer-saved files (newest: 2025.2) and Alteryx documentation. See `PLAN.md` and `skills/alteryx-bank-standards/references/SOURCES.md`.

## What you get when you pull it in

When an AI assistant is asked for anything Alteryx, the skill makes it:

1. **Decide whether Alteryx is the right home** (versus tested SQL/dbt or Python) and say so.
2. **Work without a connection to Alteryx.** It builds the workflow file, checks it, draws the canvas, and hands it over with test-open steps; the person running Designer sends back the Results messages and the saved file, and the assistant fixes by tool ID. Alteryx's MCP tools are used only if a session already has them.
3. **Build from a verified catalog**, never from memory: 53 tools with plugin string, engine entry point, anchors and a Configuration template, each marked verified or not. An unknown tool or option stops the build and asks for a template.
4. **Produce a workflow in house style**: stage containers `01 Inputs` to `05 Outputs`, a header block (purpose, owner, inputs, outputs, schedule, controls, EUC/MRM ID, change log), an intent annotation on every tool, typed inputs, explicit null rules, control totals with a Test and a control-log row.
5. **Keep the canvas readable**: left to right, stages in order, controls in their own lane, no line through a tool, crossings held to a small budget. The builder refuses to save a tangled flow and the validator fails one.
6. **Keep secrets and customer data out**: DCM or named In-DB connections only; no passwords, connection strings, user or absolute paths; only the fields an output needs, and no personal values in annotations, messages or examples.
7. **Validate and be honest about it**: a static report with rule IDs, a rendered picture of the canvas, then explicit hand-over steps for the test-open in Designer. It will not call a workflow "working" on static checks alone.

## What is in the box

| Path | What |
|---|---|
| `AGENTS.md`, `skills/alteryx-bank-standards/HANDOFF.md` | Briefing for any AI model or agent, whatever its tooling |
| `skills/alteryx-bank-standards/SKILL.md` | The skill: decision tree, how work gets done, build loop, hard rules |
| `skills/alteryx-bank-standards/references/` | Ten references: tool catalog, XML anatomy, expressions, data types, Snowflake In-DB, controls, standards, governance, validation, sources |
| `skills/alteryx-bank-standards/references/examples/` | Five worked examples on synthetic data, each with expected outputs and a canvas picture |
| `skills/alteryx-bank-standards/scripts/` | `ayx_build.py`, `ayx_validate.py`, `ayx_render.py`, `ayx_semantic_diff.py`, `ayx_harvest.py`, `ayx_catalog.py`, `run_engine.ps1` |
| `skills/alteryx-bank-standards/tests/` | The test suite |
| `GOLDEN_TEMPLATE_REQUEST.md` | What to save from your Designer to close the remaining gaps |

## Setup

```bash
python -m pip install lxml pytest
```

```bash
python -m pytest skills/alteryx-bank-standards/tests
```

Then set your Designer version and approved connection names in `skills/alteryx-bank-standards/scripts/site_profile.json`.

## Using it

- **Claude Code:** copy or symlink `skills/alteryx-bank-standards/` into your skills folder; it triggers on Alteryx requests.
- **Any other model or agent:** point it at `AGENTS.md`. The handoff explains what to do with or without the ability to run code, and ends with a starting prompt you can paste.

Independent project: not affiliated with or endorsed by Alteryx, Snowflake or any bank.

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. It is provided as is, without warranty: this is a draft that has not been run in Alteryx, and the standards and governance text are proposals, not advice.

## What it does not do

- It has not been run by the Alteryx Engine, and its layout checks model Designer's drawing rather than reproduce it. The first test-open is the real test.
- It will not generate database Input/Output tools until the DCM serialization is harvested from your Designer, nor an In-DB append (only create and overwrite are verified).
- The standards, the customer-data rules and the governance checklist are a proposal, not ratified bank policy.
- The examples use finance data. They are patterns, not a statement of scope.
- It does not re-lay-out a workflow someone else drew; it reports what is tangled and where.
