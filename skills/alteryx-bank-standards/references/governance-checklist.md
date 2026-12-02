# Governance checklist

What has to be true before an Alteryx workflow, and especially an AI-generated one, feeds management, Board, financial or regulatory output, or a decision about a customer. It applies to every team in the bank. Regulatory and product facts are sourced in `SOURCES.md`. The process steps are a proposed standard for the bank's Alteryx CoE, EUC and model risk functions to confirm; nothing here replaces their policies.

An AI-generated workflow is a draft from an unaccountable author. Every control below applies to it in full, plus one more: a named person opens it, runs it, reads it tool by tool and signs for it.

## 1. Classify it first

Four questions, answered in the README and the inventory:

**Is it a model?** The April 2026 interagency guidance (Federal Reserve SR 26-2, OCC Bulletin 2026-13, FDIC FIL-15-2026, which replaced SR 11-7) defines a model as a complex quantitative method that applies statistical, economic or financial theory to turn inputs into quantitative estimates. It excludes simple arithmetic and deterministic rule-based processing. The guidance is aimed mainly at organisations above $30 billion in assets and says that failing to follow it does not by itself draw supervisory criticism; the bank's own model risk policy decides what applies.

| The workflow… | Likely classification | Examples |
|---|---|---|
| estimates or scores something using theory or fitted parameters | Model, or a component of one. Goes to model risk. | credit loss or allowance estimation, a credit or fraud score, statistically tuned transaction-monitoring thresholds, deposit decay or prepayment assumptions, a segmentation fitted in the workflow |
| prepares, maps or aggregates data that a model consumes | Model input. Needs lineage, input controls and change control in proportion to the model's materiality. | loan attributes for a loss model, instrument data for an interest-rate risk engine, customer features for a monitoring or scoring model |
| does deterministic arithmetic, rule-based selection or reconciliation | Not a model. An EUC or governed tool. | GL to subledger reconciliation, rollforwards, exception and ageing reports, rule-based eligibility lists, report assembly, a sensitivity calculation with supplied factors |

The guidance does not use the term "end-user computing". Its footnote 3 leaves governance of tools outside the model definition to the bank's own risk management, and that is where an EUC policy applies. Generative and agentic AI are outside the guidance's scope, so the AI that drafted the workflow is governed by the bank's AI policy, not by SR 26-2.

When unsure, ask model risk. Do not self-classify a borderline case as "not a model".

**Is it in a financial-reporting or regulatory chain?** If its output reaches the financial close, a regulatory return or filing (for example FR Y-9C, the Call Report, FR 2052a, HMDA) or SOX-scoped disclosure, it needs EUC inventory registration, a risk rating, access control, change logs, input and output reconciliation, and retained evidence.

**Does it touch customer or employee data, or drive a decision about a customer?** Then the data rules in `bank-standards.md` apply, the README records the data classification, and a workflow that drives credit, pricing, eligibility or marketing selection goes to Compliance before it is built.

**How material is it?** The rating drives how much of sections 3 to 7 is mandatory. Record who rated it and when.

## 2. Should it be in Alteryx?

Before building: if the logic is stable, high-volume, Snowflake-to-Snowflake and regulatory-critical, the governed home is tested SQL (dbt or Snowflake), with Alteryx around it for reconciliation and packaging. Record the decision.

## 3. Build standards

- [ ] Meets `bank-standards.md`.
- [ ] `ayx_validate.py` passes in the production profile with no errors; every warning is fixed or explained in the README.
- [ ] No credentials, connection strings, user paths or real customer data in the workflow, the README, the examples or the commit.
- [ ] Only the fields the output needs are carried; identifiers are dropped at the first Select; no personal values in annotations or Message text.
- [ ] Native tools only, or a recorded approval for each exception.
- [ ] Parameters (as-of date, schema, scenario, tolerance) are constants or interface questions.
- [ ] Controls and a control log per `controls-and-reconciliation.md`.
- [ ] If AI-generated: the prompt or request, the skill version and the validator report are attached to the change ticket.

## 4. Connections and environments

- [ ] Every connection is a DCM connection. Server runs in **DCM Enforced** mode, where a workflow with an embedded password does not run. (DCM Only still lets legacy embedded passwords run; a FIPS Server is fixed on Enforced.)
- [ ] Creating, editing and sharing DCM assets is permissioned (required since 2024.1). Production credentials are shared for execution only.
- [ ] Server Synchronization is set so production DCM connections cannot be pulled into Designer to build new workflows.
- [ ] Dev, test and production each have their own connection. **DCM Connection Handling** rules on each Server map the workflow's connection ID to that environment's connection at run time, so the `.yxmd` is promoted unchanged. Server Curators own the rules.
- [ ] In-DB connections used on Server are System connections.
- [ ] The service identity has least privilege: read on sources, write on the staging and audit schemas, `CREATE TABLE` where In-DB temp tables need it.

Confirm the Server's DCM mode and synchronization setting with the Alteryx admin team; this skill has not seen them.

## 5. Lifecycle

| Step | Who | Evidence |
|---|---|---|
| 1. Request with purpose, consumers, classification | Requester | ticket |
| 2. Build in Designer or with this skill, on dev connections. An AI-generated file is opened and run in Designer by the developer before anything else. | Developer | Git branch |
| 3. Static validation | Developer | `ayx_validate.py --json` report |
| 4. Run on dev; compare to expected results | Developer | run log, comparison |
| 5. Peer review (section 6) | A second analyst who did not build it | signed checklist |
| 6. Publish to Dev Server | Developer | Server version |
| 7. UAT on Test Server with production-like DCM connections | Business owner | UAT sign-off, control-log rows |
| 8. Change approval | CAB or delegated approver | approval record |
| 9. Promote to Prod Server; connections swapped by DCM rules | Release owner, not the developer | Server version, schedule |
| 10. Schedule, alert on failure, monitor | Owner | schedule, alert routing |
| 11. Periodic review and recertification | Owner, CoE | review record |

The person who builds does not approve or promote.

## 6. Peer review

The reviewer opens the workflow in Designer and checks:

- [ ] It runs clean on the dev data and reproduces the expected results.
- [ ] The header, README and annotations describe what the tools actually do.
- [ ] Every input is the system of record for that data, at the right as-of.
- [ ] Every filter and exclusion is intended, annotated and counted in the controls.
- [ ] Joins: key choice, key types, duplicates on either side, and what happens to unmatched rows.
- [ ] Null rules are explicit and correct for the measure.
- [ ] Calculations match the documented method (day count, sign convention, rounding).
- [ ] Controls would actually fail if the data were wrong. Break the input on purpose and watch the Test fire.
- [ ] Tolerances are justified, not chosen to make the run pass.
- [ ] Outputs have the agreed schema; nothing extra flows through.
- [ ] No hardcoded dates, paths or connection details.
- [ ] `ayx_semantic_diff.py` against the last approved version shows only the intended changes.

A reviewer who cannot explain a tool sends the workflow back.

## 7. Version control

Two systems, each for its job:

- **Git** is the record of source. Commit the Designer re-saved file (after test-open), the README, expected outputs and the validator report. One workflow change per commit.
- **Alteryx Server** version history is the record of what ran. Note the Git commit in the Server version comment.

Layout edits change `<Position>` and bury the real change. Use the semantic diff:

```bash
git config diff.ayx.textconv "python skills/alteryx-bank-standards/scripts/ayx_semantic_diff.py --textconv"
```

```bash
printf '*.yxmd diff=ayx\n*.yxmc diff=ayx\n*.yxwz diff=ayx\n' >> .gitattributes
```

Designer's own Compare Workflows is the visual equivalent for reviewers.

## 8. Certification

A workflow or macro is certified by the CoE when all of these hold:

- [ ] Classified, inventoried and risk-rated.
- [ ] Passed peer review and UAT; evidence retained.
- [ ] Validator clean in the production profile.
- [ ] Owner and backup named; both can run and rerun it.
- [ ] Controls proven to fail on bad data.
- [ ] Runs on Server under a service identity, not a person's account.
- [ ] Recertification date set.

Only certified assets feed regulatory or Board reporting. Certified macros live in the shared library; a change to one triggers regression of its callers.

## 9. Evidence to keep for every production run

| Evidence | Where |
|---|---|
| Control-log row: run id, timestamp, workflow, version, as-of, counts, sums, variances, status | audit table |
| Engine or Server run log and result | Server job history |
| Workflow version that ran | Server version id plus Git commit |
| Break report, if any, and its resolution | case or ticket |
| Parameters used | control-log row |
| Who ran it, or which schedule | Server |

Retention follows the bank's records schedule for the report the workflow feeds.

## 10. If agent access to Alteryx is ever granted

Today an AI assistant here usually has no connection to Alteryx: it writes a file and a person runs it. That is itself a control, since nothing runs without a named person opening it. If the bank later permits Alteryx's MCP Server, an agent could run governed workflows as the signed-in user, within that user's permissions, and qualifying runs consume Automation Credits. Before that is switched on:

- [ ] A workflow exposed as an agent tool is certified first.
- [ ] Its parameters are constrained (dates, enumerations), never free text that reaches SQL or a file path.
- [ ] It has no side effects beyond its documented outputs.
- [ ] Access to the MCP capability is role-controlled by a Workspace Admin.
- [ ] Agent-triggered runs write the same control log as scheduled ones.
