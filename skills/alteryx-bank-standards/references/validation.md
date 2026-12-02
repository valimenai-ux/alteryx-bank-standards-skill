# Validation

A generated workflow is unproven until a person has run it in Designer. Steps 1 to 3 are done by the assistant and need nothing but Python. Step 5, the test-open, is done by the user and is the normal way a workflow gets run: there is usually no connection from the assistant to Alteryx. Step 4 is an extra that applies only where an Engine or Alteryx tools happen to be reachable.

| Step | What it proves | Tool |
|---|---|---|
| 1. Well-formed | It is UTF-8 XML | `ayx_validate.py` |
| 2. Structure | IDs, connections, plugins, anchors, engine settings are consistent | `ayx_validate.py` |
| 3. Policy and canvas | No secrets or absolute paths; documented; has controls; the canvas is easy to follow | `ayx_validate.py` |
| 4. Engine run (rarely available) | Tools configure and execute; outputs are produced | `AlteryxEngineCmd.exe` via `run_engine.ps1`, or Alteryx MCP tools if the session already has them |
| 5. Test-open (the normal run) | A person sees no configuration errors, runs it and agrees with the results | the user, in Designer |

Never report a workflow as working on steps 1 to 3 alone. Say exactly which steps were done.

## Steps 1 to 3: static validation

```bash
python skills/alteryx-bank-standards/scripts/ayx_validate.py path/to/workflow.yxmd
```

| Option | Effect |
|---|---|
| `--profile development` | documentation, control and approval rules become warnings |
| `--structure-only` | skip policy; unknown plugins become warnings. For inspecting a file someone else built. |
| `--target-version 2026.2` | override `target_yxmd_ver` from `scripts/site_profile.json` |
| `--strict` | exit 1 on warnings too |
| `--json` | machine-readable report; attach it to the change ticket |

Exit codes: 0 no errors, 1 errors (or warnings with `--strict`), 2 a file could not be read.

Always show the report to the user. A warning is not noise: fix it or explain it in the README.

### Structure rules

| Rule | Checks |
|---|---|
| S001 | UTF-8 and well-formed XML |
| S002 | root is `AlteryxDocument` with a usable `yxmdVer` |
| S003 | `yxmdVer` is not newer than the target Designer version |
| S004 | `Nodes`, `Connections`, `Properties` present |
| S005 | ToolIDs are positive integers and unique document-wide |
| S006 | every connection end points to an existing ToolID |
| S007 | every plugin string is in the catalog (or allow-listed) |
| S008 | every anchor name is valid for its plugin |
| S009 | warning: a tool connected to nothing |
| S010 | node has `GuiSettings/Position`; warning if a curated tool has no `Configuration` |
| S011 | curated tools carry the right `EngineDllEntryPoint`; GUI objects carry none |
| S012 | multi-input tools: inputs named `#n`; Union `OutputOrder` and Test `Connection` refer to real inputs; under AMP every Test input has a test |
| S013 | no more than 32 incoming connections on one tool under AMP |
| S014 | on the original engine, annotation names are unique |
| S015 | AMP-only tools only in AMP workflows |
| S016 | `RuntimeProperties` ToolIds and Action destinations point to real tools |
| S017 | anchors on a macro call match the macro's Macro Input / Output names (when the `.yxmc` is found beside the workflow) |

### Policy rules

| Rule | Severity (production) | Checks |
|---|---|---|
| P101 | error | `<Passwords>` or any `*password*` element holds a value |
| P102 | error | password, token, key, AWS key id or private key pattern in any setting |
| P103 | error | user-profile path |
| P104 | error | drive-letter or UNC path |
| P105 | error | raw connection string (`odbc:`, `DSN=`…) in `File` or `Connection`; In-DB connection not in the approved list |
| P106 | error | Run Command |
| P107 | error | Python, R, Download without an allow-list entry |
| P108 | error | Browse with Disable All Browse Tools off |
| P109 | error | tool without an annotation |
| P110 | error | header Comment missing or missing a label |
| P111 | error | no controls container, or no Test / Message / Expect Equal (workflows and apps) |
| P112 | warning | tool outside any container |
| P113 | error | Cancel Running Workflow on Error is off (workflows and apps) |
| P114 | warning | layout is not horizontal |
| P115 | error | Meta Info Description or Author empty |
| P116 | warning | an input not followed directly by a Select |
| P117 | warning | Select passes unknown fields through |
| P118 | warning | maximum-size string field |
| P119 | warning | Union without error-on-mismatch, or without an output order under AMP |
| P120 | warning | Join Left or Right output unconnected |
| P121 | warning | Append Fields allows a Cartesian join |
| P122 | error / warning | an UNVERIFIED tool; an unverified Write Data In-DB mode |
| P123 | warning | `SELECT *` in a Connect In-DB query |
| P124 | warning | hardcoded date literal in an expression or query (workflows) |
| P125 | error | a Message tool's text includes a field that looks like a personal identifier (name, tax ID, account or card number, date of birth, contact details); messages are written to logs |

In the development profile P107, P109, P110, P111, P115 and P125 are warnings and P108, P113, P117 do not fire. P125 matches on field names, so it can miss a badly named field and can flag a harmless one; the pattern is `personal_field_pattern` in `site_profile.json`.

### Canvas rules

These measure whether the workflow can be followed by eye. They apply to every file, however it was produced. Errors in the production profile, warnings in development, skipped with `--structure-only`.

| Rule | Severity (production) | Checks |
|---|---|---|
| L301 | error | a connector runs right to left (horizontal layouts) |
| L302 | error | two tools overlap |
| L303 | error | more connectors cross than the budget allows: 2, plus 1 per 20 connections |
| L304 | error | a connector runs through another tool |
| L305 | warning | a tool lies outside its container's box, or two containers overlap |
| L306 | error | data flows from a later numbered stage to an earlier one |
| L307 | warning | more than 15 tools in one container |

The budget and the container limit are `layout` settings in `scripts/site_profile.json`. Raising them is a decision for the standards owner, not a way to get one workflow through.

To see what the rules see, render the canvas: `python scripts/ayx_render.py workflow.yxmd` writes `workflow.canvas.svg` with crossing connectors in red and prints the same counts.

### What static validation cannot see

- Whether an expression parses, or a field name exists upstream.
- Whether a relative path, an In-DB connection name or a table exists.
- Whether a Configuration option outside the verified set is spelled the way this Designer version expects.
- Whether the logic is right.

## Step 4: run it, where that is possible at all

Most of the time it is not: the assistant has no MCP connection to Alteryx and no Engine. Skip to step 5 and say so. Do not ask the user to set up access.

Where a run is possible:

- **Engine command line**, on a Windows machine with Designer and an Engine API licence:

```powershell
powershell -ExecutionPolicy Bypass -File skills\alteryx-bank-standards\scripts\run_engine.ps1 -Workflow C:\work\repo\workflows\fin_demo_build_v1.yxmd
```

- **Alteryx MCP tools**, only if the session already exposes them (`alteryx_local__*`, `designer_local__*`, `designer__*`). Run, read the messages, fetch metadata. Do not hand-edit the file in the same session as MCP edits.

### Reading the result

| Engine exit code | Meaning | Treat as |
|---|---|---|
| 0 | success | pass, after reading the log |
| 1 | finished with warnings | pass, after reading every warning. Conversion warnings on money fields are failures in practice. |
| 2 | errors | fail |
| anything else, or a timeout | indeterminate | fail |

Check more than the code:

- The log contains real tool messages, not only start and finish lines. A sandbox can return 0 without the Engine doing anything.
- The expected output files or tables exist and were updated by this run.
- The control-log row for this run says PASS.
- A deliberately broken input makes the Test fail. Do this once per workflow.

### Configuration-only run

To validate tool configuration and field propagation without moving data, add `updateMode="Full"` to the root element, run, and then restore the root exactly as it was (even if the run fails):

```xml
<AlteryxDocument yxmdVer="2025.1" RunE2="T" updateMode="Full">
```

Inputs are still contacted for their schema, so connections must resolve. No records flow, no outputs are written and no events fire. The Engine does not save refreshed metadata back to the file. Follow with a normal run when behaviour matters.

### Apps

```powershell
AlteryxEngineCmd.exe C:\work\app.yxwz C:\work\AppValues.xml
```

```xml
<WizardValues>
  <Value name='as_of_date'>2026-10-31</Value>
  <Value name='scenario_bps'>200</Value>
</WizardValues>
```

## Step 5: test-open in Designer

The user does this, and reports back. Give them these steps with the file, and ask for the items under "What to send back".

1. Open the file. Designer rebuilds field metadata.
2. Look for red configuration errors and yellow warnings on any tool. Click each and read it.
3. Check each Select and Join: the field lists should show the expected fields, none marked missing.
4. Run it. Read the Results window: errors, warnings, conversion errors, the Test and Message output.
5. Compare outputs with the expected results.
6. Break one input value on purpose, rerun, confirm the control fails, undo.
7. **Save from Designer.** This normalises the XML, writes metadata and assigns a WorkflowId.
8. Rerun `ayx_validate.py` on the saved file, then run `ayx_semantic_diff.py generated.yxmd saved.yxmd`. The diff should be empty or show only what Designer added. Anything else is a finding: either the generator's shape was off (fix the catalog) or Designer changed a default (record it).
9. Commit the Designer-saved file.

If Designer rewrote a tool's configuration in step 7, save that file as a golden template. That is how the catalog gets better.

### What to send back

| Item | Why |
|---|---|
| The Results window messages, copied as text | Each carries the tool name and ToolID, so a fix can be made at the exact tool |
| Which tools showed a red or yellow marker on open, before running | Configuration errors, as opposed to run-time ones |
| The file as saved by Designer | `ayx_semantic_diff.py generated saved` shows what Designer changed |
| Output row counts and totals against the expected results | Confirms the logic. Not the records themselves when they hold customer data. |
| Whether the deliberately broken input made the Test fail | Proves the control works |

Nothing else should be assumed. If only some of these come back, the status is whatever those items support.

## Common breakage

Causes and fixes are firm. Symptoms are described from general Designer behaviour and their exact wording varies by version.

| Symptom | Cause | Fix |
|---|---|---|
| File will not open; "error parsing XML" | unescaped `<`, `&` or `"` in an expression; hand-concatenated XML | build with `ayx_build.py`; S001 catches it |
| A tool shows as a blank or question-mark icon | wrong plugin string (`AlteryxBasePluginsGui.Summarize.Summarize`) | use the catalog; S007 |
| Tool is present but errors at run with "plugin not found" or an internal error | plugin right, engine entry point wrong | S011 |
| A connection line is missing after opening | wrong anchor name (`Output` on a Filter, `Duplicate` on a Unique) | S008 |
| "Tool #N: …" errors for a tool that is not on the canvas | connection or action pointing at a deleted ToolID | S006, S016; remove the stray reference |
| Two tools behave as one, or one disappears | duplicate ToolID after merging two files | S005; renumber and update every reference |
| Select or Join shows fields as missing or "Unknown" | stale cached metadata, or an upstream rename | omit metadata when generating; open and refresh in Designer |
| Union output has unexpected nulls or duplicated columns | field names differ between inputs (case and spaces count) | align names and types before the Union; error-on-mismatch |
| "This workflow was created in a newer version" | `yxmdVer` above the installed version | set `target_yxmd_ver`; S003 |
| Validator reports L303 or L304 | flow wired in an order that cannot be drawn cleanly | see "Wiring that draws cleanly" in `bank-standards.md`: upper stream to the upper anchor, inputs listed in the order they are consumed, split the stage |
| Builder refuses to save: "the canvas would be hard to follow" | same | change the flow; `allow_tangled=True` exists only to render and inspect the problem |
| Row order differs between runs or from the old engine | AMP does not preserve order | Sort before order-dependent tools; Union output order |
| Control Container, Expect Equal, Rank or Data Cleanse Pro errors | AMP is off | S015; turn AMP on, or do not use the tool |
| Test errors with "No tests are configured for input #2" | AMP requires a test for every Test input | S012 |
| Input or In-DB tool: "connection not found" or a credential prompt | DCM connection ID or In-DB connection name does not exist on this machine or Server | create or sync the connection; on Server add a DCM Connection Handling rule |
| Runs in Designer, fails on Server | user path, mapped drive, personal DCM connection, or a User (not System) In-DB connection | P103, P104; System connections; DCM sharing |
| Action does nothing in an app or macro | `ReplaceText` not present in the target value, or `Destination` path wrong | the builder refuses this; in Designer, reselect the value in the Action |
| Macro call shows no anchors, or connections drop | macro path not found, or anchor names differ from the macro's Input/Output names | relative path beside the workflow; S017 |
| Engine exits 0 but nothing was written | sandboxed run, outputs disabled, or a disabled container | check the log has tool messages; check Disable All Tools that Write Output and container state |
| "The feature … is not licensed" from the command line | no Engine API licence | use Designer or Server; confirm licensing with the admin team |
| Conversion errors on a money field | value does not fit the FixedDecimal precision, or text in a numeric column | widen the precision; fix the source; never ignore |
| In-DB tool errors on a column name | unquoted mixed-case identifier, or the same column on both sides of a Join In-DB | quote identifiers; rename keys before joining |

## When the validator and Designer disagree

Designer wins. Record what Designer did, save the file as a golden template, and update `scripts/catalog.json` (then regenerate `tool-catalog.md` and rerun the tests).
