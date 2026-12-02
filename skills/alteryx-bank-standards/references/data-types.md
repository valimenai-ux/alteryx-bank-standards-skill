# Data types

Source: the Designer Data Types page and Designer-saved files (see `SOURCES.md`).

## Field types

| Type (XML `type=`) | Holds | Size attribute | Use for |
|---|---|---|---|
| `Bool` | True / False | none | flags |
| `Byte` | 0 to 255 | none | tiny codes |
| `Int16` | ±32,767 | none | small counts |
| `Int32` | ±2.1 billion | none | counts, days |
| `Int64` | ±9.2e18 | none | keys, large counts, Summarize `Count` output |
| `FixedDecimal` | exact decimal | `precision.scale`, default `19.6`, maximum precision 50 including the point and sign | money |
| `Float` | 7 significant digits | none | avoid |
| `Double` | 15 significant digits | none | rates, ratios, betas, variances |
| `String` | fixed-length Latin-1 | characters, maximum 8192 | short codes of known length |
| `WString` | fixed-length Unicode | characters, maximum 8192 | rarely |
| `V_String` | variable-length Latin-1 | maximum characters | identifiers, codes, names without accents |
| `V_WString` | variable-length Unicode | maximum characters | free text, names |
| `Date` | `yyyy-MM-dd` | 10 | dates |
| `Time` | `HH:mm:ss` | 8 (more for sub-second precision) | times |
| `DateTime` | `yyyy-MM-dd HH:mm:ss` | 19 (more for sub-second precision) | timestamps |
| `Blob` | binary | | files and images; rare in data pipelines |
| `SpatialObj` | geometry | | location analytics; not supported In-DB |

Blob is a real type in files and tools but is not listed on the current Data Types page.

## Rules

**Money is FixedDecimal.** Use `19.2` for USD amounts and `19.6` where sub-cent precision matters (accrual factors applied later). A value that does not fit the declared precision becomes Null with a conversion error, so size generously: `19.2` holds 16 integer digits.

**Rates and ratios are Double.** A percentage field says so in its name: `rate_pct` holds 1.25 for 1.25%.

**FixedDecimal turns into Double inside an expression.** The Formula tool computes in Double and converts the result back to the output field's type. Round explicitly before that conversion:

```
Round([bal_usd] * [rate_pct] / 100, 0.01)      // output type FixedDecimal 19.2
```

**Summing money.** Summarize `Sum` on a FixedDecimal field stays FixedDecimal. Summing a Double field accumulates binary error; for control totals compare with a tolerance, never with `=`.

**Dates are Date, never strings.** A date held as V_String sorts and compares as text and breaks `DateTimeDiff`. Convert at the first Select after the input. Text that is not already ISO needs `DateTimeParse` in a Formula first.

**Keys are strings unless they are truly numeric.** Account numbers and GL accounts with leading zeros must be V_String. Join keys must have the same type on both sides; a V_String to Int64 join matches nothing or errors.

**Counts are Int64.**

**Size strings on purpose.** Designer's defaults are `V_WString` at 1073741823 and `V_String` at 2147483647. They work, but they hide truncation risk downstream (a Snowflake `VARCHAR(50)` target) and slow sorts and joins. The validator warns on maximum-size strings (rule P118).

## Setting types: the Select tool

Put a Select immediately after every input (rule P116). It is the one place types, sizes and names are decided.

```xml
<SelectFields>
  <SelectField field="acct_id" selected="True" type="V_String" size="20" />
  <SelectField field="Balance" selected="True" rename="bal_usd" type="FixedDecimal" size="19.2" />
  <SelectField field="as_of" selected="True" rename="as_of_date" type="Date" size="10" />
  <SelectField field="internal_note" selected="False" />
  <SelectField field="*Unknown" selected="False" />
</SelectFields>
```

- `type`, `size` and `rename` are optional. Leave an attribute out rather than writing it empty.
- Fields are output in the order listed when `OrderChanged` is `True`; otherwise in incoming order.
- A string that cannot convert to the target numeric or date type becomes Null and raises a conversion error. In production the workflow stops after the limit (`ConvErrorLimit`, `ConvErrorLimit_Stop`), which is what you want: bad input should not flow through as nulls.

### `*Unknown`

`*Unknown` stands for every incoming field not listed.

| Setting | Effect | Use when |
|---|---|---|
| `selected="False"` | Unlisted fields are dropped | Controlled pipelines: a new upstream column cannot reach an output or a Snowflake table unnoticed. This is the standard. |
| `selected="True"` | Unlisted fields pass through with their incoming type | Exploration, or the embedded Select inside Join and Append Fields where you want everything |

The validator warns when a top-level Select in a production build passes unknown fields through (rule P117).

## Text Input

Text Input guesses types from the cell text. Under AMP it creates maximum-size string and integer fields and does not turn `T`/`F` into Bool. Treat everything coming out of a Text Input as untyped and fix it in the Select that follows. An empty cell is `<c />` and arrives as Null or an empty string depending on the guessed type; state the null rule in the next Formula.

## Snowflake mapping

Typical mapping, for sizing decisions. It is not taken from an Alteryx page; check the table Alteryx actually creates on the first run.

| Alteryx | Snowflake |
|---|---|
| `FixedDecimal p.s` | `NUMBER(p, s)` |
| `Double` | `FLOAT` |
| `Int64` | `NUMBER(19, 0)` |
| `V_String n` / `V_WString n` | `VARCHAR(n)`; maximum field size 16 MB |
| `Date` | `DATE` |
| `DateTime` | `TIMESTAMP_NTZ` |
| `Bool` | `BOOLEAN` |

Set the connection's Table/FieldName SQL style to Quoted: with None, Snowflake upper-cases every identifier, and mixed-case names need quoting. In-DB tools cannot change types in Select In-DB; cast in the Connect In-DB query or with Formula In-DB.

## Comparing datasets (Expect Equal)

Expect Equal matches loosely on type family and strictly on value: all integer types match each other, Float matches Double, all string types match each other, FixedDecimal matches only FixedDecimal. Sizes are ignored. String values compare case-sensitively and floats must be exactly equal, so round both sides first.
