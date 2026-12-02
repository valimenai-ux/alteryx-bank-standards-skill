# Expression language

Alteryx formula syntax as used in Formula, Filter (Custom), Multi-Row Formula, Test, Message and Action expressions. Signatures are from help.alteryx.com (`functions/*.html`) and Alteryx's own `formula-syntax.md`; see `SOURCES.md`. This page covers the functions most workflows use and where people get hurt; the full list is on Alteryx's Functions help pages.

In-DB tools do **not** use this language. Formula In-DB and Filter In-DB take the database's SQL (Snowflake SQL, double-quoted identifiers).

## References

| Thing | Syntax | Notes |
|---|---|---|
| Field | `[bal_usd]` | Brackets always. Names are case-insensitive. |
| Previous / next row | `[Row-1:bal_usd]`, `[Row+1:bal_usd]` | Multi-Row Formula only |
| User constant | `[User.tolerance_usd]` in an expression; `%User.as_of_date%` for text substitution | Substitution happens before parsing, so `"%User.as_of_date%"` inside quotes yields a string |
| App / macro answer | `%Question.as_of_date%` | Text substitution. Question constants are not listed in the expression editor but work. |
| Engine constant | `[Engine.WorkflowDirectory]`, `[Engine.WorkflowFileName]`, `[Engine.TempFilePath]`, `[Engine.Version]`, `[Engine.GuiInteraction]`, `[Engine.IterationNumber]` | In paths use the `%Engine.WorkflowDirectory%` form. `IterationNumber` exists only in batch and iterative macros and starts at 0. `[Engine.GuiInteraction]` is False when run from the command line or Server. |
| Record number | `[_RecordNumber_]` | Message tool expressions only |

`[Engine.ModuleDirectory]` appears in old workflows but is not on the current constants page. Use `[Engine.WorkflowDirectory]`.

## Literals

- Strings take double or single quotes: `"ACTIVE"`, `'ACTIVE'`.
- Dates are strings in ISO form: `"2026-10-31"`, `"2026-10-31 17:00:00"`.
- Booleans are `True` / `False` (or 1 / 0).
- Null is `Null()`.
- Comments: `// to end of line` and `/* block */`.

## Operators

| Group (binds tightest first) | Operators |
|---|---|
| 1 | `*` `/` |
| 2 | `+` `-` |
| 3 | `<=` `<` `>=` `>` `IN` `NOT` |
| 4 | `=` (also `==`) `!=` |
| 5 | `AND` `&&` `OR` `||` |

Gotchas:

- **`AND` and `OR` have the same precedence and evaluate left to right.** `[a] OR [b] AND [c]` is `([a] OR [b]) AND [c]`, the opposite of SQL. Always parenthesise mixed conditions.
- `/` always returns a Double, even for two integers.
- String comparison with `=` ignores case. Use `EqualStrings(a, b)` for a case-sensitive test.
- `+` concatenates strings. A number must be converted first: `"Total " + ToString([n])`.
- `value IN ("A", "B")` and `value NOT IN (...)` take literal lists.

## Conditionals

```
IF [status] = "ACTIVE" THEN [bal_usd] ELSEIF [status] = "DORMANT" THEN 0 ELSE Null() ENDIF
IIF([bal_usd] > 0, "ASSET", "LIABILITY")
Switch([segment], "OTHER", "RET", "Retail", "COM", "Commercial")
```

`Switch(Value, Default, Case1, Result1, …)`: the default is the **second** argument, not the last.

Every branch of one expression must return a type compatible with the output field.

## Nulls

| Expression | Result |
|---|---|
| `1 + Null()` | Null |
| `"ABC" + Null()` | `"ABC"` |
| `Null() = Null()` | True |
| `[x] = Null()` where x has a value | False |
| `[x] != Null()` where x has a value | True |
| `[x] > Null()` or `[x] < Null()` | False |

- `IsNull(v)` is true only for Null. `IsEmpty(v)` is true for Null or `""`.
- `Coalesce(v1, v2, …)` returns the first non-null value.
- A null in a sum of money makes the total null. Handle nulls explicitly, before the arithmetic, and write the rule in the annotation:

```
IF IsNull([bal_usd]) THEN 0 ELSE [bal_usd] ENDIF
```

## Numbers

| Function | Notes |
|---|---|
| `Round(x, mult)` | Rounds to the nearest **multiple**, not to a number of decimals. `Round(1.227, 0.01)` is 1.23; `Round(55.34, 2)` is 56; `Round(1234, 100)` is 1200. Negative exact halves round up: `Round(-1.5, 1)` is -1. |
| `CEIL(x, [mult])`, `FLOOR(x, [mult])` | Round up / down to a multiple |
| `ABS(x)`, `POW(x, e)`, `SQRT(x)`, `Mod(n, d)`, `LOG(x)` (natural), `EXP(x)` | |
| `Min(a, b, …)`, `Max(a, b, …)`, `Bound(x, min, max)`, `BETWEEN(x, min, max)` | Across values in one row, not across rows (that is Summarize) |
| `ToNumber(x, [bIgnoreErrors], [keepNulls], [decimalSeparator])` | String to number |
| `ToString(x, numDec, [addThousandsSeparator], [decimalSeparator])` | Number to string with `numDec` decimals |
| `CompareEpsilon(a, b, epsilon)` | Float comparison within a tolerance |

Money:

- A FixedDecimal field becomes a Double inside any expression (15 significant digits). For balances up to the trillions with cents this is exact enough, but round the result (`Round(…, 0.01)`) before writing it back to a FixedDecimal field.
- Never compare money with `=`. Use a tolerance: `ABS([a] - [b]) <= 0.005`.
- The finance functions (`FinanceNPV`, `FinanceXNPV`, `FinanceIRR`, `FinancePV`, `FinancePMT`, …) exist; check their argument order on Alteryx's Finance Functions help page before use.

## Strings

| Function | Notes |
|---|---|
| `Trim(s, [chars])`, `TrimLeft`, `TrimRight` | Default trims whitespace |
| `Left(s, n)`, `Right(s, n)`, `Length(s)` | |
| `Substring(s, start, [length])` | **0-based** start: `Substring("949-222-4356", 4, 8)` is `"222-4356"` |
| `FindString(s, target)` | 0-based position, -1 when absent |
| `GetWord(s, n)`, `GetPart(s, delimiter, index)` | 0-based |
| `Contains(s, target, [CaseInsensitive=1])`, `StartsWith`, `EndsWith` | Case-insensitive by default |
| `Replace(s, target, replacement)`, `ReplaceFirst`, `ReplaceChar` | |
| `Uppercase(s)`, `LowerCase(s)`, `TitleCase(s)` | |
| `PadLeft(s, len, char)`, `PadRight` | Useful for fixed-width keys |
| `REGEX_Match(s, pattern, [icase])` | Must match the **whole** string |
| `REGEX_Replace(s, pattern, replace, [icase])` | Groups are `$1`, `$2` |
| `REGEX_CountMatches(s, pattern, [icase])` | |

## Dates and times

Dates are stored as ISO strings: Date `yyyy-MM-dd`, DateTime `yyyy-MM-dd HH:mm:ss`, Time `HH:mm:ss`. Dates before 1400-01-01 cannot be processed.

| Function | Notes |
|---|---|
| `DateTimeToday()` | Today as a Date (no time) |
| `DateTimeNow([tz])` | Now, to the second |
| `DateTimeStart()` | When the workflow started. Use this for a run timestamp so every row gets the same value. |
| `DateTimeAdd(dt, i, u)` | `u` is `"days"`, `"months"`, `"years"`, `"hours"`… Adding months clamps to month end. Fractions are truncated. |
| `DateTimeDiff(dt1, dt2, u)` | `dt1 - dt2` as an integer, **truncated, not rounded**. In months it counts whole months only. |
| `DateTimeTrim(dt, t)` | `t` is `"firstofmonth"`, `"lastofmonth"`, `"year"`, `"month"`, `"day"`, `"hour"`… |
| `DateTimeFirstOfMonth()`, `DateTimeLastOfMonth()` | Of the current month; last is 23:59:59 |
| `DateTimeYear(dt)`, `DateTimeMonth(dt)`, `DateTimeDay(dt)`, `DateTimeQuarter(dt, [Q1Start])` | |
| `DateTimeWorkDays(dt1, dt2, [StartOfWeek])` | Working days between; no holiday calendar |
| `DateTimeParse(string, format, [language], [tz])` | String in a given format to ISO |
| `DateTimeFormat(dt, format, [language], [tz])` | ISO to a string |
| `ToDate(x)`, `ToDateTime(x)` | Conversions |

Format specifiers: `%Y` year, `%m` month, `%d` day, `%H` hour, `%M` minute, `%S` second, `%b` short month name, `%B` month name, `%y` two-digit year.

Day counts:

```
// Actual days between two dates
DateTimeDiff([end_date], [start_date], "days")

// Month-to-date days including the as-of date
DateTimeDiff([as_of_date], DateTimeTrim([as_of_date], "firstofmonth"), "days") + 1

// Actual/360 accrual
Round([bal_usd] * [rate_pct] / 100 * [days] / 360, 0.01)
```

30/360 needs its own logic; put it in a certified macro, not in each workflow.

Never hardcode a date in an expression. Use a user constant or an interface question; the validator warns on a quoted ISO date in a Filter, Formula or query (rule P124).

## How expressions are stored

| Tool | Where | Escaping |
|---|---|---|
| Formula | attribute `FormulaField/@expression` | `"` → `&quot;`, `<` → `&lt;`, `&` → `&amp;`, newline → `&#10;` |
| Filter (Custom) | element `<Expression>` | `<` → `&lt;`, `&` → `&amp;` |
| Multi-Row Formula | element `<Expression>` | same |
| Test | element `<Value>` | same |
| Message | elements `<Filter>` and `<MessageExpression>` | same |
| Formula In-DB | attribute `FormulaField/@expression` (SQL) | as Formula |
| Connect In-DB | element `<Query>` (SQL) | as Filter |

Give `ayx_build.py` the plain expression; lxml does the escaping. Do not pre-escape, or `&lt;` is written as `&amp;lt;`.

## Checking an expression

There is no offline parser here, and usually no connection to Alteryx. So:

1. Keep expressions simple and built from the functions on this page.
2. The test-open in Designer is the check: an invalid expression shows as a red configuration error on the tool, and the Results window names the tool and the position of the error. Ask the user to paste that message back.
3. Where an Engine or Alteryx's formula validation tool happens to be reachable, use it; do not plan around it.
