# Golden template request

No `./golden_templates/` folder existed when this skill was built, so its tool shapes come from public workflow files (newest: Designer 2025.2) and Alteryx documentation. Files saved by **your** Designer are the highest authority and close the gaps below.

About two hours in Designer. Part A alone unblocks most of the remaining work.

## How to make them

1. Create `golden_templates/` at the repository root.
2. For each row, start a new workflow, drop the listed tools on the canvas, configure them as described, and save with the given name. They do not need to run, but connect the tools so the anchors are recorded.
3. Use synthetic values only: no real account numbers, balances, customer names or internal host names. Table and schema names should be sandbox objects.
4. Use a **dev** DCM connection. Never a production one.
5. Do not include any workflow with an embedded password. If Designer offers to embed credentials, cancel.
6. Before committing, run the validator over the folder and read the output:

```bash
python skills/alteryx-bank-standards/scripts/ayx_validate.py --structure-only golden_templates/*.yx*
```

   A DCM connection ID (`c.cid.<guid>`) is a reference, not a secret, but check with the Alteryx admin team whether your policy allows IDs in Git. If not, keep the folder local and share only the element shapes.
7. Tell the assistant: "golden templates are in ./golden_templates, update the alteryx-bank-standards catalog from them".

## Part A: closes UNVERIFIED items (do these first)

| # | Save as | Put on the canvas | Why |
|---|---|---|---|
| A1 | `gt_dcm_input_output.yxmd` | Input Data reading a Snowflake table through a **DCM** connection; Output Data writing a table through the same DCM connection (ODBC) | How DCM is serialized in `<File>` and `<Passwords>` for this version. The only shape with no public evidence. |
| A2 | `gt_dcm_snowflake_bulk.yxmd` | Output Data using the **Snowflake Bulk Loader** with a DCM connection, local staging | The `snowbl:` form and its `FileFormat` code |
| A3 | `gt_indb_connect.yxmd` | Connect In-DB on the approved Snowflake In-DB connection (DCM-backed) → Browse In-DB | How an In-DB connection that uses DCM is referenced |
| A4 | `gt_indb_write_modes.yxmd` | One Connect In-DB feeding **five** Write Data In-DB tools, one per mode: Append Existing, Delete Data & Append, Overwrite Table (Drop), Create New Table, Create Temporary Table | `CreateMode` codes. Append is needed for the audit log. |
| A5 | `gt_indb_stream_in_modes.yxmd` | Text Input → three Data Stream In tools: Create Temporary Table, Create New Table, Overwrite Table (Drop) | `CreateMode` codes for Data Stream In |
| A6 | `gt_indb_filter_join_summarize.yxmd` | Filter In-DB in **Custom** mode with a two-condition expression (both True and False outputs connected); Join In-DB set to Left Outer and another set to Right Outer; Summarize In-DB using Count, Count Distinct, Min, Max, Avg | Custom filter shape, the `False` anchor, `JoinMode` spellings, In-DB summarize actions |
| A7 | `gt_test_types.yxmd` | One Test tool with two inputs and four tests, one of each type | Type codes for "record count matches other input" and "expression true for first record" |
| A8 | `gt_control_container.yxmd` | Two Control Containers chained: the first one's logging output connected to the second one's control input, each holding one Formula tool; AMP on | The logging output anchor name |
| A9 | `gt_rank.yxmd` | Rank tool with one group-by and one rank field | Alteryx's two references disagree on its plugin string |
| A10 | `gt_events.yxmd` | Any workflow with Workflow Configuration → Events → Send Email, "After Run with Errors", to a placeholder address | Events XML, so the skill can generate failure alerts |
| A11 | `gt_user_constant_in_query.yxmd` | A user constant `as_of_date`; Connect In-DB whose query uses `'%User.as_of_date%'`; run once and note whether it substituted | Confirms the parameter mechanism used in example (c). Put the answer in the commit message. |

## Part B: one per tool family, in your version

These tools are already verified against public files up to 2025.2. Saving them from your version confirms nothing changed and replaces public evidence with your own.

| # | Save as | Put on the canvas |
|---|---|---|
| B1 | `gt_core_prep.yxmd` | Text Input → Select (types, a rename, one field deselected, `*Unknown` off) → Formula (two expressions, one FixedDecimal, one with quotes and `<`) → Filter (Custom; both outputs connected) → Sort → Unique (both outputs) → Sample → Record ID → Multi-Row Formula with a group-by |
| B2 | `gt_core_join.yxmd` | Two Text Inputs → Join on two keys (all three outputs connected) → Union of three streams with a set output order; Append Fields; Find Replace |
| B3 | `gt_core_transform.yxmd` | Summarize (Group By, Sum, Count, Count Distinct, Min, Max, Avg, First) → Cross Tab → Transpose |
| B4 | `gt_files.yxmd` | Input Data and Output Data for CSV, YXDB and XLSX, all with paths relative to the workflow |
| B5 | `gt_controls.yxmd` | Test (one expression test), Message (one of each message type and each "when"), Expect Equal |
| B6 | `gt_cleanse.yxmd` | Data Cleansing and Data Cleanse Pro with trim, null replacement and case options set |
| B7 | `gt_containers_comment.yxmd` | A Tool Container holding two tools, a nested container, one disabled container, a Comment with multi-line text |
| B8 | `gt_indb_core.yxmd` | Connect In-DB → Select In-DB → Formula In-DB → Summarize In-DB → Union In-DB of two branches → Sample In-DB → Data Stream Out; Dynamic Output In-DB |
| B9 | `gt_standard_macro.yxmc` | Macro Input (with a field map) → Formula → Macro Output; a Text Box and a Numeric Up Down each driving an Action |
| B10 | `gt_batch_macro.yxmc` and `gt_batch_caller.yxmd` | A Control Parameter driving an Action; the caller with the control parameter mapped and a group-by set |
| B11 | `gt_iterative_macro.yxmc` | The simplest iterative macro with an iteration cap (no template exists for these yet) |
| B12 | `gt_app.yxwz` | Date, Drop Down (manual values, with a default selected), Text Box, Check Box, File Browse; one Action; one `%Question.…%` reference |
| B13 | `gt_properties.yxmd` | An empty workflow with Cancel Running Workflow on Error, Disable All Browse Tools, a record limit, one text and one numeric user constant, and every Meta Info field filled |

## Part C: facts to ask the Alteryx admin team

| # | Question | Where the answer goes |
|---|---|---|
| C1 | Exact Designer version on analyst machines and on Server (Help → About) | `target_yxmd_ver` in `skills/alteryx-bank-standards/scripts/site_profile.json` |
| C2 | Is the Engine command line licensed (Engine API)? Run `AlteryxEngineCmd.exe` on any workflow and note the message. | decides automated run vs manual test-open |
| C3 | Server DCM mode (Optional / Default / Only / Enforced) and the Server Synchronization setting | `references/governance-checklist.md` |
| C4 | Names of the approved Snowflake In-DB connections for dev, test and prod, and whether DCM Connection Handling rules exist | `approved_indb_connections` in `site_profile.json` |
| C5 | Audit schema and table for the control log; who owns the append step | `references/controls-and-reconciliation.md` |
| C6 | Is AMP mandated? Any workflows that must stay on the original engine? | builder default |
| C7 | Is any direct connection from Claude Code to Alteryx permitted (local MCP server, Engine command line)? The skill assumes no. | section 2 of `SKILL.md` |
| C8 | Does an existing CoE style guide, EUC policy or certified macro library already cover any of `references/bank-standards.md`? | reconcile the two; the bank's documents win |
| C9 | The CoE's list of function codes for workflow names, and the data-classification labels teams should record | naming and customer-data sections of `references/bank-standards.md` |
