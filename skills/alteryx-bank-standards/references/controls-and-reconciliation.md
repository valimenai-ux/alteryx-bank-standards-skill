# Controls and reconciliation

Every material output proves two things on every run: nothing was lost or duplicated on the way, and the result agrees with an independent figure within a stated tolerance. All tool shapes here are verified; the working versions are in `examples/`.

## The control-total pattern

```
input ─ Select ─┬─ … business logic … ─┬─ output
                │                      │
                └─ Summarize (in) ─┐   └─ Summarize (out) ─┐
                                   └─ Append Fields ───────┴─ Formula (variance) ─┬─ Test (fail the run)
                                                                                  └─ Message ─ Formula (log row) ─ control log
```

1. **Input totals.** Summarize with no Group By: `Count` of the key and `Sum` of each key measure, taken straight after the typing Select and before any filter.
2. **Output totals.** The same on what is written.
3. **Exclusion totals.** Every branch that drops rows (a Filter's False output, a Join's Left and Right outputs) gets its own Summarize. Rows are either kept or counted as excluded; none vanish.
4. **Bring them together.** Each total is one row, so Append Fields is safe with Cartesian mode on Error. Append in the order the totals become available. Wire the fresh total into `Targets` (the upper anchor) and the running row into `Source` (the lower one): the controls lane sits under the main flow, so fresh totals arrive from above and the lines never cross. Which side is Targets does not change the result when both sides are a single row.
5. **Variance.** One Formula: `var_count = in − kept − excluded`, `var_bal_usd` likewise.
6. **Test.** One Test tool, `ExpAll`: `[var_count] = 0 AND ABS([var_bal_usd]) <= 0.005`. With Cancel Running Workflow on Error on, a failure stops the run.
7. **Message.** States the variance in the log when the condition is true.
8. **Control-log row.** Add run metadata and write it.

Why Append Fields and not a Join: there is no key, and a missing side should fail loudly. An empty Source makes Append Fields produce no rows, the Test sees nothing and passes vacuously. Guard against it: Summarize with no Group By always returns one row (count 0, sums null) even on empty input, so feed Append Fields from Summarize, never from a raw stream.

## Tolerances

- Counts: zero.
- Money summed as FixedDecimal: zero. Compare as `ABS(x) <= 0.005` anyway, because the variance Formula computes in Double.
- Reconciliation to an independent source: a stated business tolerance held in a user constant (`[User.tolerance_usd]`), with its justification in the README. A tolerance is never tuned to make a run pass.

## Test tool

```xml
<Configuration>
  <Tests>
    <Test>
      <Name>Input reconciles to kept + excluded</Name>
      <Connection>#1</Connection>
      <Type>ExpAll</Type>
      <Value>[var_count] = 0 AND ABS([var_bal_usd]) &lt;= 0.005</Value>
    </Test>
  </Tests>
  <DontReportSubsequent value="True" />
</Configuration>
```

| Test type in Designer | XML `Type` | Status |
|---|---|---|
| Expression is True for All Records | `ExpAll` | verified |
| Record Count Matches Specific Value | `RecCountValue` | verified |
| Record Count Matches Other Input's Record Count | unknown | UNVERIFIED |
| Expression is True for First Record | unknown | UNVERIFIED |

- Each input connection is named (`#1`, `#2`) and each test names the connection it checks.
- Under AMP every connected input needs at least one test.
- `ExpAll` on a stream with no rows passes. Test a one-row totals stream, or add a `RecCountValue` test.
- `DontReportSubsequent` (on by default) suppresses the test's error when the workflow already has other errors.

## Message tool

```xml
<Configuration>
  <When>Filter</When>
  <Filter>[var_count] != 0 OR ABS([var_bal_usd]) &gt; 0.005</Filter>
  <Type>Error</Type>
  <Priority>High</Priority>
  <Transient>False</Transient>
  <MessageExpression>"Control break: count variance " + ToString([var_count])</MessageExpression>
</Configuration>
```

| Setting | Values |
|---|---|
| `When` | `First` (before first record), `Filter` (rows where the expression is true), `Last` (after last record), `All` (after downstream tools complete; not supported on AMP) |
| `Type` | `Message`, `Warning`, `Error`, `ErrorStop` (error and stop passing records) |
| `Priority` | `Normal`, `Medium`, `High`. Errors are always high. Set High on anything inside a macro so it surfaces in the caller. |

Records pass through a Message tool whatever it reports, so it can sit inline before the control-log Formula.

Use Test for pass or fail, and Message to say what broke and where. A reconciliation break that is a finding, not a failure (a GL account missing from the subledger), is a `Warning` plus a row in the break report; the run-stopping Test is reserved for "the reconciliation itself lost data".

## Reconciliation with a Join

```
left source ─ Select ─┐
                      ├─ Join ─┬─ J (matched)  ─ Formula: variance, MATCHED or AMOUNT_BREAK ─┐
right source ─ Select ┘        ├─ L (left only) ─ Formula: MISSING_IN_RIGHT ─────────────────┼─ Union ─ Filter breaks ─ report
                               └─ R (right only) ─ Formula: MISSING_IN_LEFT ─────────────────┘
```

- Aggregate both sides to the join grain first. A duplicate key on either side multiplies rows and inflates sums; a Unique tool on the key with its Duplicates output wired to a Test catches it.
- Key types must match on both sides.
- All three Join outputs are wired. The validator warns otherwise (P120).
- Give the three branches the same field names and types, then Union by name with error-on-mismatch and a set output order.
- The control: left input total = matched left + left-only; right input total = matched right + right-only.

In Snowflake, Join In-DB has no unmatched outputs. Use a full outer join and `COALESCE`; see `snowflake-indb.md`.

## Run identity and parameters

| Field | Source |
|---|---|
| `run_id` | `DateTimeFormat(DateTimeStart(), "%Y%m%d%H%M%S") + "_" + [Engine.WorkflowFileName]`. Unique per run and readable. |
| `run_ts` | `DateTimeStart()` |
| `as_of_date` | `[User.as_of_date]`, or the app question |
| `workflow_name`, `workflow_version` | literals maintained with the change log |
| `run_mode` | `IF [Engine.GuiInteraction] THEN "DESIGNER" ELSE "SERVER_OR_CLI" ENDIF` |

`DateTimeStart()` is the time the workflow started, so every row and every control in one run carries the same value. `DateTimeNow()` is the time of evaluation and can differ between tools on a long run.

Parameters are user constants (Workflow Configuration → Workflow → Constants) in scheduled workflows, and interface questions in apps and macros. On Server, a scheduled workflow that needs a new as-of date each run derives it (`DateTimeAdd(DateTimeFirstOfMonth(), -1, "days")` for prior month end) or reads it from a control table; it is never edited by hand in the XML.

## Control-log schema

One row per control per run.

```sql
CREATE TABLE IF NOT EXISTS AUDIT.ALTERYX_CONTROL_LOG (
    RUN_ID            VARCHAR(120)   NOT NULL,
    RUN_TS            TIMESTAMP_NTZ  NOT NULL,
    WORKFLOW_NAME     VARCHAR(120)   NOT NULL,
    WORKFLOW_VERSION  VARCHAR(20)    NOT NULL,
    AS_OF_DATE        DATE,
    CONTROL_NAME      VARCHAR(120)   NOT NULL,
    IN_COUNT          NUMBER(19,0),
    OUT_COUNT         NUMBER(19,0),
    EXCLUDED_COUNT    NUMBER(19,0),
    IN_AMOUNT_USD     NUMBER(19,2),
    OUT_AMOUNT_USD    NUMBER(19,2),
    EXCLUDED_AMOUNT_USD NUMBER(19,2),
    VARIANCE_COUNT    NUMBER(19,0),
    VARIANCE_USD      NUMBER(19,2),
    TOLERANCE_USD     NUMBER(19,2),
    CONTROL_STATUS    VARCHAR(10)    NOT NULL,   -- PASS | FAIL
    RUN_MODE          VARCHAR(20),
    LOADED_TS         TIMESTAMP_NTZ  DEFAULT CURRENT_TIMESTAMP()
);
```

Schema and table names are placeholders for the audit owner to confirm. The log is append-only: grant the service identity `INSERT` and `SELECT` on it, not `UPDATE` or `DELETE`.

Writing it from Alteryx: Data Stream In (bulk-load write driver) → Write Data In-DB. The verified Write Data In-DB modes are create and overwrite only, so write to a staging table and let Snowflake append it:

```sql
INSERT INTO AUDIT.ALTERYX_CONTROL_LOG (RUN_ID, RUN_TS, WORKFLOW_NAME, WORKFLOW_VERSION, AS_OF_DATE, CONTROL_NAME, CONTROL_STATUS /* … */)
SELECT RUN_ID, RUN_TS, WORKFLOW_NAME, WORKFLOW_VERSION, AS_OF_DATE, CONTROL_NAME, CONTROL_STATUS /* … */
FROM AUDIT.ALTERYX_CONTROL_LOG_STG;
```

Once the append `CreateMode` code is harvested from a golden template, the staging hop can go.

File-based workflows write the same row to `control_log.csv` beside the workflow.

## Failing, and the order things happen in

- **Cancel Running Workflow on Error** is on in production. A failed Test raises an error and the Engine stops.
- That does not guarantee the outputs were not already written: tools run as data arrives, and an output branch can finish before the control branch. Where an output must not be written unless controls pass, put the output tools in a **Control Container** fed from the control branch. The container runs only after its control input closes with at least one record, so route the Test's passing condition there (a Filter on `[control_status] = "PASS"` feeding the container's `Control` anchor). Control Container is AMP only, In-DB tools cannot be inside it, and its `Log` output anchor is unverified in real files.
- For In-DB writes, the equivalent is writing to staging and letting the Snowflake append step check `CONTROL_STATUS = 'PASS'` for the run.
- A failed run still needs its control-log row. Wire the log branch from the Message tool, not from the Test, so the FAIL row is produced before the Engine stops; on Server, the job result is the backstop.

## Alerting

Workflow Configuration → Events can send an email after a run with errors, with `%OutputLog%`, `%NumErrors%` and `%Module%` in the body. The XML for an event is unverified here, so configure it in Designer (it is preserved on re-save) or rely on Server schedule notifications. Events are not available in batch or iterative macros.

## Checklist

- [ ] Input, output and every exclusion branch are totalled.
- [ ] Counts reconcile exactly; amounts within a stated tolerance.
- [ ] The Test fails when the input is deliberately broken.
- [ ] The Message says which control broke and by how much.
- [ ] A control-log row is written on pass and on fail.
- [ ] Outputs that must not exist after a failed control are sequenced behind it.
- [ ] Tolerance and as-of date are parameters.
