# Sources and verification register

Research date: 2026-12-01. Every fact the skill relies on is listed here with where it was checked. Anything marked UNVERIFIED must not be generated; it is routed to `GOLDEN_TEMPLATE_REQUEST.md` at the repository root.

## Authority order

1. Golden templates saved from the installed Designer version (`./golden_templates/`). None exist yet.
2. Real Designer-saved files, parsed mechanically (the corpus below).
3. Alteryx's official skill repository and help.alteryx.com.
4. The research brief that commissioned this skill. Hypotheses only; several were wrong (see "Corrections to the brief").

## Evidence corpus (level 2)

554 `.yxmd` / `.yxmc` / `.yxwz` files from 13 public GitHub repositories, shallow-cloned on 2026-12-01 and parsed with lxml. No file content was copied into this skill; only structure (plugin strings, engine settings, anchor names, element shapes, option values) and counts were extracted. Public workflow files often carry embedded credentials, which is the failure this skill's validator exists to stop; none were retained.

| Repository | Commit | Files | `yxmdVer` range | Used for |
|---|---|---|---|---|
| `AdRiley/ChaosReignsWithin-Alteryx-Macros` | 8fc909e | 124 | 8.5–2019.4 | macros, interface tools, batch callers |
| `tlarsendataguy/us_airspace_data` | b609dc2 | 116 | 2021.2–2021.3 | Date question app, Test tool, joins |
| `jdunkerley/Alteryx` | 7d09c2a | 74 | 9.5–10.5 | macros, actions |
| `PacktPublishing/Alteryx-Designer-Cookbook` | 525dfb2 | 71 | 2022.1 | In-DB, batch macro and caller |
| `ramakrishna1997/Udmey-Alteryx-Training-` | 3790208 | 66 | 2021.3–2023.1 | every In-DB tool |
| `PacktPublishing/Data-Engineering-with-Alteryx` | 36b7782 | 47 | 11.0–2022.1 | In-DB (Snowflake), Test, Message, batch macros |
| `ABANISINGHA/Alteryx_workflows` | d0b92d4 | 27 | 2025.1 | Data Cleanse Pro, root attributes |
| `AkimasaKajitani/Alteryx_WorkflowDocumentation` | c0143c7 | 10 | 2025.2 | Control Container, typed Select, Union order |
| `roeperg/alteryx` | 173bdee | 8 | 2023.2 | In-DB join, union, write |
| `viniciussalum0405/desafios_alteryx` | bf2706f | 8 | 2025.1 | Expect Equal, apps |
| `Mohit-03Sharma/Sales_Profit_Analysis` | bf9f536 | 1 | 2025.2 | CSV in/out, Data Cleanse Pro |
| `shiv-io/Alteryx-Metadata-Parser` | d1cce19 | 1 | 10.5 | structure |
| `alteryx/learning-guide` | 0db30e0 | 1 | 11.7 | structure |

`yxmdVer` distribution: 2021.3 (110), 2022.1 (78), 10.0 (77), 2022.3 (62), 2021.2 (36), 2025.1 (35), 10.5 (30), 8.5 (26), 9.0 (21), 9.5 (18), 11.3 (16), 11.0 (15), 2025.2 (11), 2023.2 (8), others (11). The newest evidence is 2025.2; nothing from 2026.x was found, which is one more reason golden templates from the installed version outrank this corpus.

Regression check: the structural validator was run over all 554 files. 553 report no structural error. The one that does has a genuinely stale Action destination (a ToolID that no longer exists).

## Official Alteryx skill (level 3)

`github.com/alteryx/skills` at commit 3e44f02 (2026-11-23), plugin version 0.5.1, Apache-2.0. Read in full: `alteryx-designer/SKILL.md`, `references/workflow-xml.md`, `references/building-with-fallback.md`, `references/building-with-mcp.md`, `references/formula-syntax.md`, `references/designer-tool-reference.yaml`, `CHANGELOG.md`, `README.md`.

The recognised-plugin list in `scripts/catalog.json` (`known_plugins`) is derived from `designer-tool-reference.yaml` (Apache-2.0, Copyright Alteryx) merged with anchors seen in real files. Alteryx itself calls that YAML a discovery aid and not an authoritative schema, and this skill treats it the same way.

Facts taken from it:

| Fact | Where |
|---|---|
| Execution-path order: local MCP tools, then cloud MCP, then XML fallback only when neither works | `SKILL.md` |
| Native Designer tools required; a code tool needs a stated gap and user approval | `SKILL.md` |
| Never embed credentials, connection strings or DCM payloads | `SKILL.md`, `building-with-fallback.md` |
| AMP is selected by root `RunE2="T"` or `Properties/RunWithE2`; either is enough; macros read only the root attribute | `workflow-xml.md` |
| New workflows declare `<LayoutType>Horizontal</LayoutType>`; without it Designer shows Vertical | `workflow-xml.md`, CHANGELOG 0.3.1 |
| `updateMode="Full"` on the root gives a configuration-only validation run; the Engine does not write metadata back | `workflow-xml.md`, `building-with-fallback.md` |
| On the original engine, non-empty annotation `Name` values must be unique | `workflow-xml.md` |
| Saved node `MetaInfo` is refreshed only when a user opens and saves in Designer | `workflow-xml.md` |
| Engine exit 0 = success, 1 = success with warnings; anything else is failure; banner-only output is an indeterminate failed run | `building-with-fallback.md` |
| Engine discovery order, including the per-user `%LOCALAPPDATA%\Alteryx\bin` path | `building-with-fallback.md` |
| Since 0.5.0 the plugin no longer registers `alteryx-local`; add it with `claude mcp add alteryx-local -- alteryx-mcp-server` | CHANGELOG, README |
| Installs from Anthropic's plugin directory omit the PowerShell scripts | CHANGELOG 0.5.1 |
| Local tool prefixes `alteryx_local__*` / `designer_local__*`; cloud `designer__*` | `SKILL.md`, CHANGELOG |
| Control Container plugin and its older `CtrlContainer` spelling; engine entry point `AlteryxCtrlContainer` | `workflow-xml.md` |

## help.alteryx.com (level 3)

Base `D` = `https://help.alteryx.com/designer/current/en` (the doc set is titled Designer 2026.4). The old `help.alteryx.com/current/en/designer/...` URLs redirect there. Pages were fetched as raw HTML on 2026-12-01.

| Fact | Page |
|---|---|
| Plugin ("XML Tool Name") for every tool in the catalog | `D/tools/designer-tools-list.html` |
| Data Cleansing is `Cleanse.yxmc`; Expect Equal is listed as `ExpectEqual.yxmc` | same |
| Rank is listed as `AlteryxBasePluginsGui.Ranking.Ranking` | same |
| AMP has been the default for new workflows since 2022.1 | `D/workflows/alteryx-amp-engine.html` |
| From 2026.2, new workflows have no default option for the original engine; a workflow saved on AMP cannot be reverted | release notes, Designer 2026.2 |
| AMP-only: Control Container (2023.1), Expect Equal (2024.1), Rank (2024.2), Data Cleanse Pro (2025.1), Summarize Concatenate Distinct, Run Until Selected Tool | `D/workflows/alteryx-amp-engine/tool-use-with-amp.html` |
| At most 32 incoming connections on any tool under AMP | same, and the AMP overview |
| Record order can differ under AMP for Cross Tab, Join, Join Multiple, Multi-Row Formula, Running Total, Sort, Summarize, Tile, Union, Unique; fix with a Sort or Engine Compatibility Mode | `D/workflows/alteryx-amp-engine/alteryx-engine-and-amp--main-differences.html` |
| Text Input under AMP creates maximum-size fields and does not convert T/F to Bool | same |
| Command line: `AlteryxEngineCmd.exe MyWorkflow.yxmd`; apps take an `AppValues.xml` (`<WizardValues>`); `/amp` forces AMP | `D/workflows/run-workflows-via-command-line.html` |
| Return codes 0 success, 1 warnings exist, 2 errors exist | same |
| An Engine API license is required for `AlteryxEngineCmd.exe` | same |
| Default install path `C:\Program Files\Alteryx\bin`; from 2026.1 the default install is per-user | same; `D/version-updates.html` |
| Field types, String/WString 8192 limit, Fixed Decimal default 19.6 and maximum precision 50, Date/Time/DateTime formats, no dates before 1400-01-01 | `D/file-types-support/data-types.html` |
| Fixed Decimal becomes Double inside a Formula expression | same |
| Function signatures and operator rules in `expression-language.md` | `D/functions/*.html`, `D/functions/operators.html` |
| Engine constants: TempFilePath, Version, WorkflowDirectory, WorkflowFileName, GuiInteraction, IterationNumber | `D/tools/preparation/formula-tool/constants.html` |
| Workflow Configuration runtime options, Events tab, Meta Info fields | `D/workflows/workflow-configuration.html` |
| "Disable All Tools that Write Output" covers Output Data, Email and Amazon S3 Upload only | same |
| Test tool test types; Message tool options and AMP limitation; Expect Equal comparison rules | `D/tools/developer/test-tool.html`, `message-tool.html`, `expect-equal-tool.html` |
| Control Container behaviour and limits | `D/tools/developer/control-container-tool.html` |
| DCM modes and their behaviour; FIPS Server is fixed on DCM Enforced; DCM always on since 2023.2 | `D/tools/dcm---designer.html`; `https://help.alteryx.com/server/current/en/configure/system-settings/dcm---server.html` |
| DCM Connection Handling rules for dev/test/prod; connection ID format `c.cid.<guid>` | `https://help.alteryx.com/server/current/en/administer-alteryx-server/dcm-connection-handling.html` |
| DCM permissions since 2024.1; Server Synchronization options | `.../use-alteryx-server-ui/data-connection-manager--server-ui.html`; the DCM Server page |
| In-DB tool list, temp-table behaviour, Server needs System connections | `D/tools/in-database-overview.html` |
| Write Data In-DB output modes; Update/Delete only for SQL Server ODBC; Merge only for Databricks Unity Catalog | `D/tools/in-database/write-data-in-db-tool.html` |
| Snowflake: read, write and In-DB; bulk staging options; chunk size 1–999 MB; quoted identifiers; `snowbl:` prefix; basic authentication deprecated by Snowflake | `D/data-sources/snowflake.html` |
| Designer release dates and builds, 2025.1 to 2026.4 | `https://help.alteryx.com/release-notes/en/designer-release-notes/...` |
| Local MCP server needs the Alteryx One app, Designer 2026.2+, .NET 8 Desktop Runtime, and Alteryx Skills | `https://help.alteryx.com/developer-help/en/install-alteryx-mcp-server-dependencies.html` |
| Cloud MCP server uses OAuth 2.0 with PKCE; qualifying runs consume Automation Credits from 2026-10-01 | `https://help.alteryx.com/agent-studio/en/alteryx-mcp-server.html` |
| Skills install and invocation for Claude Code | `https://help.alteryx.com/developer-help/en/get-started-with-alteryx-skills.html` |

Alteryx Knowledge Base (not the help site): the Snowflake Bulk Loader can be the Write driver of an In-DB connection, which is what Data Stream In uses. `https://knowledge.alteryx.com/index/s/article/How-to-Connect-to-Snowflake-from-Alteryx`.

## Regulators (level 3)

| Fact | Source |
|---|---|
| SR 26-2, Revised Guidance on Model Risk Management, 2026-04-17; supersedes SR 11-7 and SR 21-8; most relevant above $30 billion in total assets | `https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm` and attachment `SR2602a1.pdf` (12 pages, read in full) |
| OCC Bulletin 2026-13, same date; rescinds Bulletins 2011-12, 1997-24, 2021-19 and the Comptroller's Handbook MRM booklet | `https://www.occ.gov/news-issuances/bulletins/2026/bulletin-2026-13.html` |
| FDIC FIL-15-2026, same date; rescinds FIL-22-2017 and FIL-27-2021 | `https://www.fdic.gov/news/financial-institution-letters/2026/agencies-revise-interagency-model-risk-management-guidance` |
| Model definition; exclusion of simple arithmetic and deterministic rule-based processes; generative and agentic AI out of scope; footnote 3 on governing tools outside the definition; non-compliance alone does not draw supervisory criticism | the Fed attachment, sections II–VI |

## Corrections to the brief

| Brief said | What the evidence shows |
|---|---|
| AMP has been the default since 2025.2 | Default for new workflows since 2022.1. The 2026.2 change removed the original-engine option for new workflows. |
| Root is `<AlteryxDocument yxmdVer>` only | Files from 2023.2 on also carry `RunE2="T"` on the root (53 of 54 corpus files at 2023.2 or later). |
| Copilot was renamed "Ask Alteryx" in Summer 2026 | The release notes use the Ask Alteryx name from August 2025. |
| MCP Server and Alteryx Skills went GA on 2026-09-09 | The press release is dated 2026-09-09 but does not say "generally available"; trade press describes Skills as a preview on GitHub. UNVERIFIED. |
| The command line needs the "API & Command Line w/ Scheduler" license | The help page says an Engine API license. The older product name and the "API or FlowChartMode" error text could not be confirmed (Community returned HTTP 403). |
| Expect Equal is a plugin | Both are true: real 2025.1 files use the native `AlteryxBasePluginsGui.ExpectEqual.ExpectEqual` (AMP); the tools list shows the legacy macro `ExpectEqual.yxmc`. |
| Rank has a known plugin string | Alteryx's tools list and Alteryx's skill reference disagree (`Ranking.Ranking` vs `Rank.Rank`), and no real file was found. UNVERIFIED. |
| The Union cap of 32 inputs is Union-specific | It applies to any tool under AMP. |
| SR 26-2 supports EUC framing directly | The guidance never uses "end-user computing". The hook is footnote 3: the bank sets governance for tools outside the model definition. |
| `[Engine.ModuleDirectory]` is a current constant | It appears in old files but not on the current constants page. Use `[Engine.WorkflowDirectory]`. |
| V_String/V_WString "2147483647 everywhere" | No documented limit. Real files show Designer writing 1073741823 for V_WString and 2147483647 for V_String as defaults. |
| The plugin auto-configures `alteryx-local` | Not since plugin 0.5.0; add it yourself. |
| Alteryx's tool reference gives Condition anchors | Its YAML says `True Connection` / `False Connection`; 20 real connections use `True Condition` / `False Condition`, which matches Alteryx's own `workflow-xml.md`. |

## New facts the brief did not have

- A macro's Macro Input and Macro Output `<Name>` values are the anchor names on the calling node (460 caller connections checked; 459 match, 1 does not).
- Batch macro callers store `<Value name="ControlParams"><![CDATA[Control Parameter (N)=field\n]]></Value>` and connect the control stream to an anchor named `Control`.
- Interface tools have an empty node `Configuration`; their definitions live in root `Properties/RuntimeProperties`. A Drop Down is serialized as question type `ListBox`.
- Question values are referenced as `%Question.<name>%` (101 uses in the corpus).
- Data Cleanse Pro's engine entry point is `AlteryxDataCleanse`.
- Every In-DB tool uses `EngineDll="LockInEngine.dll"` with entry point `AlteryxLockIn<Tool>`.
- Connect In-DB stores the name of a saved connection in `<Connection>`, plus the SQL in `<Query>`.
- A real file contained `<Node>` elements inside a tool's data; tools must be enumerated from root `Nodes` and nested `ChildNodes`, never by a blind search for `Node`.

## Still UNVERIFIED (see the golden-template request)

1. How a DCM connection is serialized in Input Data, Output Data, Connect In-DB and Data Stream In for the installed version. The docs confirm only that a connection ID is stored and looks like `c.cid.<guid>`.
2. Write Data In-DB `CreateMode` codes other than `Create` and `Overwrite` (Append Existing, Delete Data & Append, Create Temporary Table).
3. Data Stream In `CreateMode` codes other than `TempTable`.
4. Filter In-DB in Custom mode; Join In-DB `LEFT` / `RIGHT` spellings; Summarize In-DB actions beyond GroupBy and Sum.
5. The Snowflake bulk form of Output Data (`snowbl:`), including its `FileFormat` code.
6. Rank plugin string and engine entry point.
7. Test tool type codes for "record count matches other input" and "expression true for first record".
8. Control Container `Log` output anchor (named in Alteryx's reference; never seen connected).
9. Events (email on error) XML.
10. The `/amp` flag's position on the command line, and the exact licence that enables the Engine in this estate.
11. Whether `%User.<name>%` is substituted inside a Connect In-DB `<Query>` (used in example c; standard for other tools).
12. Everything Alteryx Community would have settled: the site returned HTTP 403 to every fetch.

## Not run

No workflow in this package has been opened in Designer or run by the Engine. The build machine is macOS with no Alteryx installation. "Verified" on this page means "matches Designer-saved files and Alteryx documentation", not "executed".
