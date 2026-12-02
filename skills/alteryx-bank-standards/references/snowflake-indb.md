# Snowflake and In-Database patterns

Rule: data that lives in Snowflake is processed in Snowflake. Alteryx In-DB tools build one SQL statement and Snowflake runs it; rows cross the network only at Data Stream Out, Browse In-DB and Data Stream In.

Sources: Alteryx In-Database overview, tool pages and the Snowflake data-source page; real In-DB workflow files (see `SOURCES.md`). Shapes not seen in a real file are marked UNVERIFIED.

## When not to use Alteryx at all

If every input and the output are Snowflake tables, the logic is stable, the volume is large, and the result feeds regulatory or Board reporting, write it as tested SQL (dbt or a Snowflake task) and keep Alteryx for the reconciliation and packaging around it. The decision tree is in `SKILL.md`.

## How In-DB works

- **Connect In-DB** starts a query: a named connection plus SQL.
- Filter, Formula, Join, Select, Summarize, Union and Sample In-DB each wrap the previous query in another `SELECT`.
- Nothing runs until a terminal tool: **Write Data In-DB**, **Data Stream Out** or **Browse In-DB**.
- **Data Stream In** uploads in-memory rows to a temporary table so they can join the In-DB stream.
- Temporary tables are dropped at the end of the run. They are created as permanent tables and then deleted, so the connection's role needs `CREATE TABLE` in the working schema. After a crash, the next In-DB run cleans up leftovers from the previous three days.
- Cancelling a workflow in Designer (2023.2+) cancels the running Snowflake statements.
- In-DB connections cannot cross a Control Container boundary. Spatial objects are not supported In-DB.

## Connections

`<Connection>` in Connect In-DB and Data Stream In holds the **name** of a saved In-DB connection:

```xml
<Configuration>
  <Connection>SNOWFLAKE_ANALYTICS_DEV</Connection>
  <Query>SELECT "SEGMENT", "ACCT_ID", "BAL_USD" FROM "ACCT_BAL_DAILY" WHERE "AS_OF_DATE" = '%User.as_of_date%'</Query>
</Configuration>
```

- The name is a placeholder until the Alteryx admin team supplies the approved connection names. Put them in `approved_indb_connections` in `scripts/site_profile.json`; the validator then rejects any other name.
- The saved connection holds the read driver, the write driver and the credential reference. It must be backed by DCM. Never put `odbc:DSN=…` or any credential in the workflow; real public files do exactly that, and the validator fails it (rules P102, P105).
- For Server runs the In-DB connection type must be System, with a System DSN.
- Set a default database, schema and warehouse on the driver or DSN.
- Snowflake is retiring username-and-password sign-in. Use key-pair or OAuth through DCM.
- How a DCM-backed In-DB connection serializes in this Designer version is UNVERIFIED; a name-only `<Connection>` is what public files show. Confirm with a golden template (item 1 in the request).

Environment promotion: the workflow keeps one connection reference. On Server, DCM Connection Handling rules swap the dev connection for test or production at run time, without editing the `.yxmd`.

## The standard shape

```
Connect In-DB ─┐
Connect In-DB ─┼─ Summarize / Join / Formula In-DB ─ Select In-DB ─┬─ Write Data In-DB        (result stays in Snowflake)
Connect In-DB ─┘                                                   └─ Data Stream Out ─ Select ─ Test / Message ─ control log
                                                                                                          │
                                                                              Data Stream In ─ Write Data In-DB (audit)
```

1. One Connect In-DB per source. List columns; filter in the `WHERE` clause; never `SELECT *` (rule P123).
2. Aggregate In-DB before any join that would multiply rows.
3. Write the result with Write Data In-DB. It is an `INSERT … SELECT` inside Snowflake; no data moves.
4. Stream out only what the controls need: one row per segment, or one row of totals. If a detail extract really is needed, stream it out after the last filter.
5. Type the streamed-out rows with a Select, then Test and Message.

## Tool notes

| Tool | Verified shape | Limits |
|---|---|---|
| Connect In-DB | `<Connection>` name + `<Query>` | |
| Filter In-DB | Simple mode only (`Field`, `Operator`, `Operand`) | Custom mode is UNVERIFIED: put predicates in the Connect In-DB query |
| Formula In-DB | `<FormulaField field type expression>` with SQL | Each expression sees the incoming columns only, like one `SELECT` list. Repeat a sub-expression rather than relying on a field created in the same tool. |
| Join In-DB | `JoinMode` `INNER` or `FULL` | One `Output` anchor; no unmatched outputs. `LEFT`/`RIGHT` spellings are UNVERIFIED. Rename keys so the two sides have no column in common. |
| Summarize In-DB | `GroupBy`, `Sum` | Other actions UNVERIFIED In-DB: aggregate in the query instead |
| Select In-DB | select, rename, reorder | No type changes |
| Union In-DB | `ByName`, `FieldMode` `All` or `Subset` | Inputs are named `#1`, `#2`… |
| Data Stream Out | optional sort | The only place rows leave Snowflake |
| Data Stream In | connection name, `TempTable` | Other creation modes UNVERIFIED |
| Write Data In-DB | `<Table>`, `CreateMode` `Create` or `Overwrite` | See below |
| Dynamic Output In-DB | emits the generated SQL as a row | Good run evidence: stream it to the control log |

### Finding breaks with a full outer join

Join In-DB has no Left and Right outputs. To reconcile two tables In-DB, use `FULL` and compute the variance with `COALESCE`:

```
VARIANCE_USD = COALESCE("CLOSE_BAL_USD", 0) - (COALESCE("OPEN_BAL_USD", 0) + COALESCE("NET_FLOW_USD", 0))
```

A key present on one side only then shows as a full-amount variance instead of disappearing.

## Writing to Snowflake

Write Data In-DB output modes in the product: Append Existing, Delete Data & Append, Overwrite Table (Drop), Create New Table, Create Temporary Table, Update Rows, Delete Rows, Merge Tables.

| Mode | XML `CreateMode` | Status |
|---|---|---|
| Create New Table | `Create` | verified |
| Overwrite Table (Drop) | `Overwrite` | verified |
| Append Existing | unknown | UNVERIFIED |
| Delete Data & Append | unknown | UNVERIFIED |
| Create Temporary Table | unknown | UNVERIFIED |
| Update Rows, Delete Rows | n/a | documented for SQL Server ODBC only |
| Merge Tables | n/a | documented for Databricks Unity Catalog only |

Until the append code is harvested, the pattern is:

1. Write Data In-DB **overwrites a staging table** (`…_STG`).
2. A Snowflake task or a reviewed `INSERT … SELECT` / `MERGE` moves staging rows into the permanent table.

That split also keeps history-table DML in Snowflake, where it can be tested and audited. `cfg.write_indb(table, "Append", force=True)` exists for when the code is known; the validator flags any unverified code (rule P122).

`Overwrite` drops and recreates the table: grants and clustering on it are lost. Use it on staging tables only.

"Disable All Tools that Write Output" does not stop In-DB writes. To dry-run, disable the outputs container.

### Bulk loading

Bulk load matters only when rows travel from Alteryx memory into Snowflake:

| Route | Driver |
|---|---|
| Data Stream In | the In-DB connection's Write driver. Set it to the Snowflake Bulk Loader. |
| Output Data | a Snowflake Bulk connection (`snowbl:` for DSN-less). XML form UNVERIFIED. |

Bulk loader settings:

- Staging: local (User Stage, Table Stage or a named internal stage) or Amazon S3. Local with User Stage needs nothing provisioned. A named internal stage must exist first.
- Chunk size 1 to 999 MB. Snowflake's own guidance is compressed files of roughly 100 to 250 MB; the Alteryx page states no default, so check the value on the connection.
- Compression: GZip.
- Threads: 0 uses Snowflake's default of 4.
- The loader is write-only, and each `COPY` takes up to 1000 files.
- Maximum text field 16 MB.

Row-by-row ODBC inserts are acceptable only for a handful of rows. A control-log row through a bulk temp table is fine and keeps one write path.

## Warehouses and cost

- Use a separate, right-sized warehouse for loading where the estate provides one.
- In-DB pushes work to the warehouse on the connection. A badly written join burns credits there instead of memory here. Aggregate first, filter first, and look at the generated SQL (Dynamic Output In-DB) before scheduling.
- Query tagging (`ALTER SESSION SET QUERY_TAG`) would tie Snowflake query history to a run. In-DB tools have no verified Pre-SQL hook in this catalog; if tagging is required, set a default tag on the service user or ask for a golden template of the connection's Pre-SQL option.

## Controls in SQL

Compute control totals where the data is:

```sql
SELECT COUNT(*) AS "ROW_COUNT", SUM("BAL_USD") AS "SUM_BAL_USD"
FROM "ACCT_BAL_DAILY" WHERE "AS_OF_DATE" = '%User.as_of_date%'
```

One Connect In-DB for the source totals, one for the target totals after the write, full-join them In-DB or stream both out (two rows), then Test in memory. Streaming out two rows costs nothing; streaming out the detail to count it defeats the purpose.

A target-side total must be read after the write completes. In-DB tools give no ordering guarantee between two branches; sequence them with a Control Container around the in-memory read-back, or run the read-back as a second workflow. In-DB tools themselves cannot sit inside the container.

## Parameters

- `%User.as_of_date%` in a `<Query>` is text substitution. It is the standard mechanism for other tools; inside a Connect In-DB query it is UNVERIFIED here, so confirm it on the first test-open (item 11 in `SOURCES.md`).
- Substituted text goes straight into SQL. Only ever substitute values the workflow owner sets (constants, Date and Drop Down questions). Never substitute a free-text Text Box answer into a query.

## Worked example

`examples/c_snowflake_rollforward/` uses only the verified shapes above.
