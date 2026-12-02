# Tool catalog

Generated from `scripts/catalog.json` by `scripts/ayx_catalog.py --markdown`. Do not edit by hand: change the JSON and regenerate.

Evidence corpus: 554 Designer-saved .yxmd/.yxmc/.yxwz files from 13 public GitHub repositories (yxmdVer 8.5 to 2026.1), parsed mechanically; see references/SOURCES.md.
Official reference: alteryx/skills @ 3e44f02 (2026-11-23), alteryx-designer/references/designer-tool-reference.yaml, Apache-2.0.

## How to read the status

| Status | Meaning |
|---|---|
| VERIFIED (real files) | Plugin, engine entry point, anchors and Configuration shape all observed in Designer-saved files. |
| PARTLY VERIFIED | Plugin, engine and anchors observed in files; some Configuration options not observed (see common_mistakes). |
| OFFICIAL REFERENCE ONLY | Named in Alteryx's reference only; no real file found. |
| UNVERIFIED | Conflicting or no evidence; the builder refuses to emit it. |

Rules that apply to every tool:

- Any tool can receive an `Action` connection from an Action tool, and some receive `Question` directly from an interface tool.
- `{placeholders}` in templates are yours to fill. Everything else is copied from Designer-saved files.
- A golden template from the installed Designer version outranks everything on this page.
- If a tool or option is not here, stop and request a golden template. Do not guess.

## Summary

| Tool | Plugin | Engine entry point | Inputs | Outputs | Status | Files |
|---|---|---|---|---|---|---|
| Input Data | `AlteryxBasePluginsGui.DbFileInput.DbFileInput` | AlteryxDbFileInput | none | Output | VERIFIED (real files) | 194 |
| Output Data | `AlteryxBasePluginsGui.DbFileOutput.DbFileOutput` | AlteryxDbFileOutput | Input | none | VERIFIED (real files) | 76 |
| Text Input | `AlteryxBasePluginsGui.TextInput.TextInput` | AlteryxTextInput | none | Output | VERIFIED (real files) | 170 |
| Browse | `AlteryxBasePluginsGui.BrowseV2.BrowseV2` | AlteryxBrowseV2 | Input | none | VERIFIED (real files) | 208 |
| Select | `AlteryxBasePluginsGui.AlteryxSelect.AlteryxSelect` | AlteryxSelect | Input | Output | VERIFIED (real files) | 284 |
| Filter | `AlteryxBasePluginsGui.Filter.Filter` | AlteryxFilter | Input | False, True | VERIFIED (real files) | 215 |
| Formula | `AlteryxBasePluginsGui.Formula.Formula` | AlteryxFormula | Input | Output | VERIFIED (real files) | 282 |
| Multi-Row Formula | `AlteryxBasePluginsGui.MultiRowFormula.MultiRowFormula` | AlteryxMultiRowFormula | Input | Output | VERIFIED (real files) | 56 |
| Sort | `AlteryxBasePluginsGui.Sort.Sort` | AlteryxSort | Input | Output | VERIFIED (real files) | 97 |
| Unique | `AlteryxBasePluginsGui.Unique.Unique` | AlteryxUnique | Input | Duplicates, Unique | VERIFIED (real files) | 29 |
| Sample | `AlteryxBasePluginsGui.Sample.Sample` | AlteryxSample | Input | Output | VERIFIED (real files) | 64 |
| Record ID | `AlteryxBasePluginsGui.RecordID.RecordID` | AlteryxRecordID | Input | Output | VERIFIED (real files) | 42 |
| Data Cleanse Pro | `AlteryxBasePluginsGui.DataCleansePro.DataCleansePro` | AlteryxDataCleanse | Input | Output | VERIFIED (real files) | 20 |
| Rank | `UNVERIFIED` | unknown | none | none | UNVERIFIED | 0 |
| Join | `AlteryxBasePluginsGui.Join.Join` | AlteryxJoin | Left, Right | Join, Left, Right | VERIFIED (real files) | 107 |
| Union | `AlteryxBasePluginsGui.Union.Union` | AlteryxUnion | Input | Output | VERIFIED (real files) | 86 |
| Append Fields | `AlteryxBasePluginsGui.AppendFields.AppendFields` | AlteryxAppendFields | Source, Targets | Output | VERIFIED (real files) | 52 |
| Find Replace | `AlteryxBasePluginsGui.FindReplace.FindReplace` | AlteryxFindReplace | Source, Targets | Output | VERIFIED (real files) | 24 |
| Summarize | `AlteryxSpatialPluginsGui.Summarize.Summarize` | AlteryxSummarize | Input | Output | VERIFIED (real files) | 118 |
| Cross Tab | `AlteryxBasePluginsGui.CrossTab.CrossTab` | AlteryxCrossTab | Input | Output | VERIFIED (real files) | 44 |
| Transpose | `AlteryxBasePluginsGui.Transpose.Transpose` | AlteryxTranspose | Input | Output | VERIFIED (real files) | 31 |
| Test | `AlteryxBasePluginsGui.Test.Test` | AlteryxTest | Input | none | VERIFIED (real files) | 11 |
| Message | `AlteryxBasePluginsGui.Message.Message` | AlteryxMessage | Input | Output | VERIFIED (real files) | 37 |
| Expect Equal | `AlteryxBasePluginsGui.ExpectEqual.ExpectEqual` | AlteryxExpectEqual | Actual, Expected | none | VERIFIED (real files) | 1 |
| Dynamic Rename | `AlteryxBasePluginsGui.DynamicRename.DynamicRename` | AlteryxDynamicRename | Source, Targets | Output | PARTLY VERIFIED | 18 |
| Control Container | `AlteryxGuiToolkit.ControlContainer.ControlContainer` | AlteryxCtrlContainer | Control | Log | VERIFIED (real files) | 2 |
| Tool Container | `AlteryxGuiToolkit.ToolContainer.ToolContainer` | none (GUI only) | none | none | VERIFIED (real files) | 112 |
| Comment | `AlteryxGuiToolkit.TextBox.TextBox` | none (GUI only) | none | none | VERIFIED (real files) | 60 |
| Macro Input | `AlteryxBasePluginsGui.MacroInput.MacroInput` | AlteryxMacroInput | none | Output, Question | VERIFIED (real files) | 196 |
| Macro Output | `AlteryxBasePluginsGui.MacroOutput.MacroOutput` | AlteryxMacroOutput | Input | none | VERIFIED (real files) | 194 |
| Control Parameter | `AlteryxGuiToolkit.Questions.ControlParam.ControlParam` | none (GUI only) | none | Question | VERIFIED (real files) | 15 |
| Action | `AlteryxGuiToolkit.Action.Action` | none (GUI only) | Question | Action | VERIFIED (real files) | 76 |
| Date | `AlteryxGuiToolkit.Questions.Date.Date` | none (GUI only) | none | Question | PARTLY VERIFIED | 1 |
| Drop Down | `AlteryxGuiToolkit.Questions.DropDownListBox.DropDown` | none (GUI only) | none | Question | VERIFIED (real files) | 25 |
| Text Box | `AlteryxGuiToolkit.Questions.TextBox.QuestionTextBox` | none (GUI only) | none | Question | VERIFIED (real files) | 42 |
| Tab (interface container) | `AlteryxGuiToolkit.Questions.Tab.Tab` | none (GUI only) | none | none | VERIFIED (real files) | 231 |
| Connect In-DB | `LockInGui.LockInInput.LockInInput` | AlteryxLockInInput | none | Output | VERIFIED (real files) | 15 |
| Filter In-DB | `LockInGui.LockInFilter.LockInFilter` | AlteryxLockInFilter | Input | False, True | PARTLY VERIFIED | 9 |
| Formula In-DB | `LockInGui.LockInFormula.LockInFormula` | AlteryxLockInFormula | Input | Output | VERIFIED (real files) | 8 |
| Join In-DB | `LockInGui.LockInJoin.LockInJoin` | AlteryxLockInJoin | Left, Right | Output | VERIFIED (real files) | 6 |
| Summarize In-DB | `LockInGui.LockInSummarize.LockInSummarize` | AlteryxLockInSummarize | Input | Output | VERIFIED (real files) | 5 |
| Select In-DB | `LockInGui.LockInSelect.LockInSelect` | AlteryxLockInSelect | Input | Output | VERIFIED (real files) | 6 |
| Union In-DB | `LockInGui.LockInUnion.LockInUnion` | AlteryxLockInUnion | Input | Output | VERIFIED (real files) | 6 |
| Sample In-DB | `LockInGui.LockInSample.LockInSample` | AlteryxLockInSample | Input | Output | PARTLY VERIFIED | 1 |
| Data Stream In | `LockInGui.LockInStreamIn.LockInStreamIn` | AlteryxLockInStreamIn | Input | Output | VERIFIED (real files) | 3 |
| Data Stream Out | `LockInGui.LockInStreamOut.LockInStreamOut` | AlteryxLockInStreamOut | Input | Output | VERIFIED (real files) | 3 |
| Write Data In-DB | `LockInGui.LockInOutput.LockInOutput` | AlteryxLockInOutput | Input | Output | VERIFIED (real files) | 2 |
| Browse In-DB | `LockInGui.LockInBrowse.LockInBrowse` | AlteryxLockInBrowse | Input | none | PARTLY VERIFIED | 12 |
| Dynamic Output In-DB | `LockInGui.LockInDynamicOutput.LockInDynamicOutput` | AlteryxLockInDynamicOutput | Input | Output | PARTLY VERIFIED | 2 |
| Run Command | `AlteryxBasePluginsGui.RunCommand.RunCommand` | AlteryxRunCommand | Input | Output | VERIFIED (real files) | 11 |
| Python | `JupyterCode` | AlteryxJupyter | Input | Output1, Output2, Output3, Output4, Output5 | VERIFIED (real files) | 8 |
| R | `AlteryxRPluginGui.R` | AlteryxR | Input | Output1, Output2, Output3, Output4, Output5 | VERIFIED (real files) | 2 |
| Download | `AlteryxConnectorGui.Download.Download` | AlteryxDownload | Input | Output | VERIFIED (real files) | 36 |

## In/Out

### Input Data (`input_data`)

- Status: **VERIFIED (real files)**, seen in 194 real files.
- Plugin: `AlteryxBasePluginsGui.DbFileInput.DbFileInput`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxDbFileInput"`
- Input anchors: none
- Output anchors: `Output` (398)
- Notes: YXDB form: `<File OutputFileName="" FileFormat="19" SearchSubDirs="False" RecordLimit="">{relative_path}.yxdb</File><FormatSpecificOptions/>`.

```xml
<Configuration><Passwords/><File OutputFileName="" RecordLimit="" SearchSubDirs="False" FileFormat="0">{relative_path}.csv</File><FormatSpecificOptions><CodePage>28591</CodePage><Delimeter>,</Delimeter><IgnoreErrors>False</IgnoreErrors><FieldLen>254</FieldLen><AllowShareWrite>False</AllowShareWrite><HeaderRow>True</HeaderRow><IgnoreQuotes>DoubleQuotes</IgnoreQuotes><ImportLine>1</ImportLine></FormatSpecificOptions></Configuration>
```

Common mistakes:

- `<Passwords>` must stay empty; a non-empty value is an embedded (encrypted) password and fails policy.
- `Delimeter` is Alteryx's own spelling; `Delimiter` is silently ignored.
- FileFormat codes verified in files: 0 = CSV, 19 = YXDB, 25 = XLSX, 23 = ODBC. Other codes are unverified.
- ODBC form seen in files is `odbc:DSN=...|||"TABLE"` with FileFormat 23. The DCM form is UNVERIFIED: harvest it from a golden template.

### Output Data (`output_data`)

- Status: **VERIFIED (real files)**, seen in 76 real files.
- Plugin: `AlteryxBasePluginsGui.DbFileOutput.DbFileOutput`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxDbFileOutput"`
- Input anchors: `Input` (175)
- Output anchors: none
- Notes: YXDB form: `<File MaxRecords="" FileFormat="19">{relative_path}.yxdb</File><Passwords/><Disable>False</Disable><FormatSpecificOptions><WriteCompatibleVersion>False</WriteCompatibleVersion><NoSpatialIndex>False</NoSpatialIndex><SaveSource>True</SaveSource><SuppressBlankFile>False</SuppressBlankFile></FormatSpecificOptions><MultiFile value="False"/>`.

```xml
<Configuration><File MaxRecords="" FileFormat="0">{relative_path}.csv</File><Passwords/><Disable>False</Disable><FormatSpecificOptions><LineEndStyle>CRLF</LineEndStyle><Delimeter>,</Delimeter><ForceQuotes>False</ForceQuotes><HeaderRow>True</HeaderRow><CodePage>28591</CodePage><WriteBOM>True</WriteBOM><SuppressBlankFile>False</SuppressBlankFile></FormatSpecificOptions><MultiFile value="False"/></Configuration>
```

Common mistakes:

- Element order differs from Input Data: `File` comes before `Passwords`.
- Workflow-level 'Disable All Tools that Write Output' covers Output Data, Email and Amazon S3 Upload only, not In-DB writes.
- Snowflake bulk (`snowbl:`) and DCM forms are UNVERIFIED in XML: harvest from a golden template.

### Text Input (`text_input`)

- Status: **VERIFIED (real files)**, seen in 170 real files.
- Plugin: `AlteryxBasePluginsGui.TextInput.TextInput`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxTextInput"`
- Input anchors: none
- Output anchors: `Output` (350)
- AMP: Under AMP, Text Input creates maximum-size string and integer fields and does not convert T/F to Bool. Always follow with a Select that sets types.

```xml
<Configuration><NumRows value="{n}"/><Fields><Field name="{field}"/></Fields><Data><r><c>{value}</c></r></Data></Configuration>
```

Common mistakes:

- `NumRows` must equal the number of `<r>` rows.
- Each `<r>` needs one `<c>` per field, in field order. An empty cell is `<c/>`.

### Browse (`browse`)

- Status: **VERIFIED (real files)**, seen in 208 real files.
- Plugin: `AlteryxBasePluginsGui.BrowseV2.BrowseV2`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxBrowseV2"`
- Input anchors: `Input` (529)
- Output anchors: none
- Policy: Not allowed in the production profile.

```xml
<Configuration/>
```

Common mistakes:

- Designer writes a `<TempFile>` with a user-profile path into saved Browse tools. Never copy that element.
- Not allowed in the production profile.

## Preparation

### Select (`select`)

- Status: **VERIFIED (real files)**, seen in 284 real files.
- Plugin: `AlteryxBasePluginsGui.AlteryxSelect.AlteryxSelect`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxSelect"`
- Input anchors: `Input` (787)
- Output anchors: `Output` (892)

```xml
<Configuration><OrderChanged value="False"/><CommaDecimal value="False"/><SelectFields><SelectField field="{field}" selected="True" rename="{new_name}" type="{type}" size="{size}"/><SelectField field="*Unknown" selected="False"/></SelectFields></Configuration>
```

Common mistakes:

- `rename`, `type` and `size` are optional attributes; omit them rather than writing empty strings.
- `*Unknown` controls fields not listed. `selected="False"` drops new upstream columns (controlled pipelines); `True` passes them through.
- FixedDecimal size is written as `precision.scale`, e.g. `size="19.6"` (seen in files).

### Filter (`filter`)

- Status: **VERIFIED (real files)**, seen in 215 real files.
- Plugin: `AlteryxBasePluginsGui.Filter.Filter`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxFilter"`
- Input anchors: `Input` (394)
- Output anchors: `False` (103), `True` (404)

```xml
<Configuration><Expression>{expression}</Expression><Mode>Custom</Mode></Configuration>
```

Common mistakes:

- Outputs are `True` and `False`, not `Output`.
- Simple mode has a different shape (`<Mode>Simple</Mode><Simple><Operator/><Field/><Operands>…`); prefer Custom for generated workflows.

### Formula (`formula`)

- Status: **VERIFIED (real files)**, seen in 282 real files.
- Plugin: `AlteryxBasePluginsGui.Formula.Formula`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxFormula"`
- Input anchors: `Input` (743)
- Output anchors: `Output` (798)

```xml
<Configuration><FormulaFields><FormulaField expression="{expression}" field="{field}" size="{size}" type="{type}"/></FormulaFields></Configuration>
```

Common mistakes:

- The expression is an XML attribute: `"` becomes `&quot;`, `<` becomes `&lt;`, `&` becomes `&amp;`, newline becomes `&#10;`. Let an XML library do it.
- Several `FormulaField` elements in one tool run top to bottom; later ones can use fields created earlier.
- FixedDecimal inside an expression is converted to Double (15 significant digits).

### Multi-Row Formula (`multi_row_formula`)

- Status: **VERIFIED (real files)**, seen in 56 real files.
- Plugin: `AlteryxBasePluginsGui.MultiRowFormula.MultiRowFormula`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxMultiRowFormula"`
- Input anchors: `Input` (103)
- Output anchors: `Output` (112)
- AMP: Record order can differ under AMP; sort explicitly before this tool.

```xml
<Configuration><UpdateField value="False"/><UpdateField_Name>{existing_field}</UpdateField_Name><CreateField_Name>{new_field}</CreateField_Name><CreateField_Type>{type}</CreateField_Type><CreateField_Size>{size}</CreateField_Size><OtherRows>NULL</OtherRows><NumRows value="1"/><Expression>{expression}</Expression><GroupByFields><Field field="{group_field}"/></GroupByFields></Configuration>
```

Common mistakes:

- `OtherRows` values seen in files: `Empty`, `NULL`, `Nearest`.
- Row references are `[Row-1:field]` and `[Row+1:field]`.

### Sort (`sort`)

- Status: **VERIFIED (real files)**, seen in 97 real files.
- Plugin: `AlteryxBasePluginsGui.Sort.Sort`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxSort"`
- Input anchors: `Input` (147)
- Output anchors: `Output` (172)

```xml
<Configuration><SortInfo locale="1033"><Field field="{field}" order="Ascending"/></SortInfo></Configuration>
```

Common mistakes:

- `order` is `Ascending` or `Descending`.
- `locale` is a Windows LCID; 1033 is en-US. Designer writes the author's locale.

### Unique (`unique`)

- Status: **VERIFIED (real files)**, seen in 29 real files.
- Plugin: `AlteryxBasePluginsGui.Unique.Unique`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxUnique"`
- Input anchors: `Input` (36)
- Output anchors: `Duplicates` (4), `Unique` (34)
- AMP: Which duplicate is kept can differ under AMP unless the input is sorted.

```xml
<Configuration><UniqueFields><Field field="{field}"/></UniqueFields></Configuration>
```

Common mistakes:

- Outputs are `Unique` and `Duplicates` (plural). `Duplicate` is wrong.

### Sample (`sample`)

- Status: **VERIFIED (real files)**, seen in 64 real files.
- Plugin: `AlteryxBasePluginsGui.Sample.Sample`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxSample"`
- Input anchors: `Input` (135)
- Output anchors: `Output` (141)

```xml
<Configuration><Mode>First</Mode><N>{n}</N><GroupFields orderChanged="False"/></Configuration>
```

Common mistakes:

- `Mode` values seen in files: `First`, `Last`, `Skip`, `Sample`.

### Record ID (`record_id`)

- Status: **VERIFIED (real files)**, seen in 42 real files.
- Plugin: `AlteryxBasePluginsGui.RecordID.RecordID`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxRecordID"`
- Input anchors: `Input` (51)
- Output anchors: `Output` (69)

```xml
<Configuration><FieldName>{field}</FieldName><StartValue>1</StartValue><FieldType>Int64</FieldType><FieldSize>8</FieldSize><Position>0</Position></Configuration>
```

### Data Cleanse Pro (`data_cleanse_pro`)

- Status: **VERIFIED (real files)**, seen in 20 real files.
- Plugin: `AlteryxBasePluginsGui.DataCleansePro.DataCleansePro`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxDataCleanse"`
- Input anchors: `Input` (36)
- Output anchors: `Output` (36)
- AMP: AMP only (2025.1+).

```xml
<Configuration><RemoveNullRows value="False"/><RemoveNullColumns value="False"/><RemoveTabsLineBreaksAndDuplicates value="False"/><RemoveLeadingAndTrailingWhitespace value="True"/><RemoveAllWhitespaces value="False"/><RemoveHTMLTags value="False"/><RemoveInvisibleCharacters value="False"/><Fields><Field value="*Unknown" selected="True"/></Fields><RemoveLetters value="False"/><RemoveNumbers value="False"/><RemovePunctuation value="False"/><Letters value=""/><Numbers value=""/><Punctuations value=""/><Exceptions value=""/><Checkbox_ReplaceStringColumns value="False"/><Checkbox_ReplaceNumericColumns value="False"/><radioButton_ReplaceNullwithBlanks value="True"/><radioButton_ReplaceBlankswithNulls value="False"/><radioButton_ReplaceNullwithZero value="True"/><radioButton_ReplaceZerowithNulls value="False"/><ReplaceWithBlanks value="False"/><ReplaceWithZero value="False"/><CheckBox_ModifyCase value="False"/><ModifyCase value="none"/></Configuration>
```

Common mistakes:

- Engine entry point is `AlteryxDataCleanse`, not `AlteryxDataCleansePro`.
- Null replacement silently changes control totals; document every rule in the annotation and prefer explicit Formula rules for money fields.

### Rank (`rank`)

- Status: **UNVERIFIED**, seen in 0 real files.
- Plugin: `UNVERIFIED`
- Engine: unknown.
- Input anchors: none
- Output anchors: none
- AMP: AMP only (2024.2+).
- Notes: Alteryx's own sources disagree: the Designer Tools List gives `AlteryxBasePluginsGui.Ranking.Ranking`; the official skill's tool reference gives `AlteryxBasePluginsGui.Rank.Rank`. No real file found. Do not generate until a golden template settles it.

## Join

### Join (`join`)

- Status: **VERIFIED (real files)**, seen in 107 real files.
- Plugin: `AlteryxBasePluginsGui.Join.Join`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxJoin"`
- Input anchors: `Left` (234), `Right` (234)
- Output anchors: `Join` (233), `Left` (77), `Right` (43)
- AMP: AMP uses a hash join, so output is not sorted by key as it was on the original engine. Sort afterwards if order matters.

```xml
<Configuration joinByRecordPos="False"><JoinInfo connection="Left"><Field field="{left_key}"/></JoinInfo><JoinInfo connection="Right"><Field field="{right_key}"/></JoinInfo><SelectConfiguration><Configuration outputConnection="Join"><OrderChanged value="False"/><CommaDecimal value="False"/><SelectFields><SelectField field="Right_{right_key}" selected="False" rename="Right_{right_key}" input="Right_"/><SelectField field="*Unknown" selected="True"/></SelectFields></Configuration></SelectConfiguration></Configuration>
```

Common mistakes:

- Inputs are `Left` and `Right`. Outputs are `Join` (matched), `Left` and `Right` (unmatched).
- Leaving the `Left` and `Right` outputs unconnected hides reconciliation breaks. Wire both to a control.
- Multiple key fields: repeat `<Field>` in the same order inside both `JoinInfo` blocks.

### Union (`union`)

- Status: **VERIFIED (real files)**, seen in 86 real files.
- Plugin: `AlteryxBasePluginsGui.Union.Union`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxUnion"`
- Input anchors: `Input` (430)
- Output anchors: `Output` (202)
- Incoming connections carry `name="#1"`, `name="#2"`… on the `<Connection>` element.
- AMP: Row order across inputs is not guaranteed under AMP unless `SetOutputOrder` is True. AMP allows at most 32 incoming connections on any tool.

```xml
<Configuration><ByName_ErrorMode>Error</ByName_ErrorMode><ByName_OutputMode>All</ByName_OutputMode><Mode>ByName</Mode><SetOutputOrder value="True"/><OutputOrder><Connection>#1</Connection><Connection>#2</Connection></OutputOrder></Configuration>
```

Common mistakes:

- Every incoming connection uses anchor `Input` and carries `name="#1"`, `name="#2"`… on the `<Connection>` element.
- `OutputOrder` lists those connection names. Renaming a connection without updating it breaks the tool.
- `ByName_ErrorMode` values seen: `Warning`, `Ignore`, `Error`. Use `Error` in controlled pipelines so a schema drift stops the run.

### Append Fields (`append_fields`)

- Status: **VERIFIED (real files)**, seen in 52 real files.
- Plugin: `AlteryxBasePluginsGui.AppendFields.AppendFields`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxAppendFields"`
- Input anchors: `Source` (77), `Targets` (77)
- Output anchors: `Output` (86)

```xml
<Configuration><CartesianMode>Error</CartesianMode><SelectConfiguration><Configuration outputConnection="Output"><OrderChanged value="False"/><CommaDecimal value="False"/><SelectFields><SelectField field="*Unknown" selected="True"/></SelectFields></Configuration></SelectConfiguration></Configuration>
```

Common mistakes:

- Inputs are `Targets` (the large stream) and `Source` (the small one).
- `CartesianMode` values seen: `Error`, `Allow`. Keep `Error` unless the Source is provably a single row.

### Find Replace (`find_replace`)

- Status: **VERIFIED (real files)**, seen in 24 real files.
- Plugin: `AlteryxBasePluginsGui.FindReplace.FindReplace`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxFindReplace"`
- Input anchors: `Source` (40), `Targets` (40)
- Output anchors: `Output` (40)

```xml
<Configuration><FieldFind>{target_field}</FieldFind><FieldSearch>{lookup_key_field}</FieldSearch><ReplaceFoundField>{lookup_value_field}</ReplaceFoundField><FindMode>FindWhole</FindMode><NoCase value="False"/><MatchWholeWord value="False"/><ReplaceMode>Replace</ReplaceMode><ReplaceMultipleFound value="False"/><ReplaceAppendFields/></Configuration>
```

Common mistakes:

- Inputs are `Targets` and `Source`, the same as Append Fields.
- For GL mapping prefer a Join: Find Replace does not surface unmatched keys.

## Transform

### Summarize (`summarize`)

- Status: **VERIFIED (real files)**, seen in 118 real files.
- Plugin: `AlteryxSpatialPluginsGui.Summarize.Summarize`
- Engine: `EngineDll="AlteryxSpatialPluginsEngine.dll" EngineDllEntryPoint="AlteryxSummarize"`
- Input anchors: `Input` (259)
- Output anchors: `Output` (272)
- AMP: With Group By, output row order can differ under AMP. 'Concatenate Distinct' is AMP only.

```xml
<Configuration><SummarizeFields><SummarizeField field="{group_field}" action="GroupBy" rename="{group_field}"/><SummarizeField field="{measure}" action="Sum" rename="sum_{measure}"/><SummarizeField field="{measure}" action="Count" rename="row_count"/></SummarizeFields></Configuration>
```

Common mistakes:

- The plugin is in `AlteryxSpatialPluginsGui`, and the engine DLL is `AlteryxSpatialPluginsEngine.dll`. `AlteryxBasePluginsGui.Summarize.Summarize` does not exist.
- Actions seen in files: GroupBy, Sum, Count, CountNonNull, CountDistinct, CountDistinctNonNull, CountBlank, CountNonBlank, Min, Max, Avg, First, Last, Median, StdDev, Percentile, Concat.
- `Count` counts rows including nulls; use `CountNonNull` for populated values.

### Cross Tab (`cross_tab`)

- Status: **VERIFIED (real files)**, seen in 44 real files.
- Plugin: `AlteryxBasePluginsGui.CrossTab.CrossTab`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxCrossTab"`
- Input anchors: `Input` (68)
- Output anchors: `Output` (71)
- AMP: Output order can differ under AMP.

```xml
<Configuration><GroupFields><Field field="{group_field}"/></GroupFields><HeaderField field="{header_field}"/><DataField field="{value_field}"/><Methods><Method method="Sum"/></Methods></Configuration>
```

Common mistakes:

- Header values become column names; spaces and symbols become underscores.
- The output schema depends on the data, so follow with a Select that names the expected columns.

### Transpose (`transpose`)

- Status: **VERIFIED (real files)**, seen in 31 real files.
- Plugin: `AlteryxBasePluginsGui.Transpose.Transpose`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxTranspose"`
- Input anchors: `Input` (58)
- Output anchors: `Output` (57)

```xml
<Configuration><ErrorWarn>Warn</ErrorWarn><KeyFields><Field field="{key_field}"/></KeyFields><DataFields><Field field="{data_field}" selected="True"/><Field field="*Unknown" selected="False"/></DataFields></Configuration>
```

Common mistakes:

- Output columns are the key fields plus `Name` and `Value`.

## Developer

### Test (`test`)

- Status: **VERIFIED (real files)**, seen in 11 real files.
- Plugin: `AlteryxBasePluginsGui.Test.Test`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxTest"`
- Input anchors: `Input` (22)
- Output anchors: none
- Incoming connections carry `name="#1"`, `name="#2"`… on the `<Connection>` element.
- AMP: Under AMP, every connected input must have at least one test or the tool errors.

```xml
<Configuration><Tests><Test><Name>{test_name}</Name><Connection>#1</Connection><Type>ExpAll</Type><Value>{expression}</Value></Test></Tests><DontReportSubsequent value="True"/></Configuration>
```

Common mistakes:

- Incoming connections are named (`#1`, `#2`…) and each `<Test>` refers to one by `<Connection>`.
- Type codes seen in files: `ExpAll` (expression true for all records) and `RecCountValue` (record count equals value). The codes for the other two documented test types are UNVERIFIED.
- A failed test raises an error; with Cancel Running Workflow on Error it stops the run.

### Message (`message`)

- Status: **VERIFIED (real files)**, seen in 37 real files.
- Plugin: `AlteryxBasePluginsGui.Message.Message`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxMessage"`
- Input anchors: `Input` (69)
- Output anchors: `Output` (48)
- AMP: 'After All Down Stream Tools Have Completed' is not supported on AMP.

```xml
<Configuration><When>Filter</When><Filter>{condition}</Filter><Type>Error</Type><Priority>High</Priority><Transient>False</Transient><MessageExpression>{message_expression}</MessageExpression></Configuration>
```

Common mistakes:

- `When` values seen: `First`, `Filter`, `Last`, `All`. `Type` values seen: `Message`, `Warning`, `Error`, `ErrorStop`.
- `MessageExpression` is an expression, so literal text needs quotes.
- Records pass through regardless; it has an `Output` anchor.

### Expect Equal (`expect_equal`)

- Status: **VERIFIED (real files)**, seen in 1 real files.
- Plugin: `AlteryxBasePluginsGui.ExpectEqual.ExpectEqual`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxExpectEqual"`
- Input anchors: `Actual` (2), `Expected` (2)
- Output anchors: none
- AMP: AMP only (2024.1+). On the original engine the tool is a macro (`ExpectEqual.yxmc`).

```xml
<Configuration/>
```

Common mistakes:

- Inputs are `Expected` and `Actual`; there are no outputs and no configuration.
- Fixed Decimal only matches Fixed Decimal, and floats must be exactly equal. Round before comparing.

### Dynamic Rename (`dynamic_rename`)

- Status: **PARTLY VERIFIED**, seen in 18 real files.
- Plugin: `AlteryxBasePluginsGui.DynamicRename.DynamicRename`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxDynamicRename"`
- Input anchors: `Source` (15), `Targets` (27)
- Output anchors: `Output` (30)

```xml
<Configuration><RenameMode>Formula</RenameMode><Fields orderChanged="False"><Field name="*Unknown"/></Fields><Expression>{expression}</Expression></Configuration>
```

Common mistakes:

- Inputs are `Targets` and `Source` in files (the main stream goes to `Targets`).
- Only the `RightInputRows` mode was seen in full; the `Formula` mode template above is assembled from that shape and is UNVERIFIED.

### Control Container (`control_container`)

- Status: **VERIFIED (real files)**, seen in 2 real files.
- Plugin: `AlteryxGuiToolkit.ControlContainer.ControlContainer`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxCtrlContainer"`
- Input anchors: `Control` (2)
- Output anchors: `Log`
- Anchors named in Alteryx's reference but not seen connected in any real file: `Log`.
- AMP: AMP only (2023.1+); errors if AMP is off.

```xml
<Configuration><Caption>{caption}</Caption><Style TextColor="#314c4a" FillColor="#ecf2f2" BorderColor="#314c4a" Transparency="25" Margin="25"/><Disabled value="False"/><SuppressErrorsDesignTime>Error</SuppressErrorsDesignTime><SuppressErrorsRunTime>Error</SuppressErrorsRunTime><Folded value="False"/></Configuration>
```

Common mistakes:

- Unlike Tool Container it has EngineSettings (`AlteryxCtrlContainer`).
- Input anchor is `Control` (verified in files). The logging output anchor is `Log` per Alteryx's reference only.
- In-DB connections cannot cross the container boundary. Interface tools are not supported inside.

## Documentation

### Tool Container (`tool_container`)

- Status: **VERIFIED (real files)**, seen in 112 real files.
- Plugin: `AlteryxGuiToolkit.ToolContainer.ToolContainer`
- Engine: none. This is a GUI object with no `EngineSettings` element.
- Input anchors: none
- Output anchors: none

```xml
<Configuration><Caption>{caption}</Caption><Style TextColor="#314c4a" FillColor="#ecf2f2" BorderColor="#314c4a" Transparency="25" Margin="25"/><Disabled value="False"/><Folded value="False"/></Configuration>
```

Common mistakes:

- No EngineSettings element.
- Children go in `<ChildNodes>` after `</Properties>`; their connections stay in the root `<Connections>`.
- `Position` carries `width` and `height`.

### Comment (`comment`)

- Status: **VERIFIED (real files)**, seen in 60 real files.
- Plugin: `AlteryxGuiToolkit.TextBox.TextBox`
- Engine: none. This is a GUI object with no `EngineSettings` element.
- Input anchors: none
- Output anchors: none

```xml
<Configuration><Text>{text}</Text><Font name="Arial" size="8.25" style="0"/><TextColor name="Black"/><FillColor name="White"/><Shape shape="0"/><Justification Justification="0"/></Configuration>
```

Common mistakes:

- Not to be confused with the Text Box interface tool (`AlteryxGuiToolkit.Questions.TextBox.QuestionTextBox`).
- No EngineSettings element. `Position` carries `width` and `height`.

## Interface

### Macro Input (`macro_input`)

- Status: **VERIFIED (real files)**, seen in 196 real files.
- Plugin: `AlteryxBasePluginsGui.MacroInput.MacroInput`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxMacroInput"`
- Input anchors: none
- Output anchors: `Output` (319), `Question` (44)

```xml
<Configuration><UseFileInput value="False"/><Name>{anchor_name}</Name><Abbrev/><ShowFieldMap value="False"/><Optional value="False"/><TextInput><Configuration><NumRows value="1"/><Fields><Field name="{field}"/></Fields><Data><r><c>{value}</c></r></Data></Configuration></TextInput></Configuration>
```

Common mistakes:

- `<Name>` becomes the anchor name on the calling workflow's macro node (verified across 459 caller connections).
- The embedded Text Input is the template that defines the expected schema.

### Macro Output (`macro_output`)

- Status: **VERIFIED (real files)**, seen in 194 real files.
- Plugin: `AlteryxBasePluginsGui.MacroOutput.MacroOutput`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxMacroOutput"`
- Input anchors: `Input` (228)
- Output anchors: none

```xml
<Configuration><Name>{anchor_name}</Name><Abbrev/></Configuration>
```

Common mistakes:

- `<Name>` becomes the output anchor name on the calling workflow's macro node.

### Control Parameter (`control_param`)

- Status: **VERIFIED (real files)**, seen in 15 real files.
- Plugin: `AlteryxGuiToolkit.Questions.ControlParam.ControlParam`
- Engine: none. This is a GUI object with no `EngineSettings` element.
- Input anchors: none
- Output anchors: `Question` (17)

```xml
<Configuration/>
```

Common mistakes:

- Its presence makes the macro a batch macro; the root needs a `<BatchMacro>` block in `RuntimeProperties`.
- Node configuration is empty. The definition lives in root `RuntimeProperties/Questions`.

### Action (`action`)

- Status: **VERIFIED (real files)**, seen in 76 real files.
- Plugin: `AlteryxGuiToolkit.Action.Action`
- Engine: none. This is a GUI object with no `EngineSettings` element.
- Input anchors: `Question`
- Output anchors: `Action` (390)
- Anchors named in Alteryx's reference but not seen connected in any real file: `Question`.

```xml
<Configuration/>
```

Common mistakes:

- Node configuration is empty. The behaviour lives in root `RuntimeProperties/Actions`.
- Input anchor `Question`, output anchor `Action`; the destination tool receives it on an `Action` anchor.

### Date (`date`)

- Status: **PARTLY VERIFIED**, seen in 1 real files.
- Plugin: `AlteryxGuiToolkit.Questions.Date.Date`
- Engine: none. This is a GUI object with no `EngineSettings` element.
- Input anchors: none
- Output anchors: `Question`
- Anchors named in Alteryx's reference but not seen connected in any real file: `Question`.

```xml
<Configuration/>
```

Common mistakes:

- Seen in one real app only. Returns `yyyy-MM-dd`.

### Drop Down (`drop_down`)

- Status: **VERIFIED (real files)**, seen in 25 real files.
- Plugin: `AlteryxGuiToolkit.Questions.DropDownListBox.DropDown`
- Engine: none. This is a GUI object with no `EngineSettings` element.
- Input anchors: none
- Output anchors: `Question` (57)

```xml
<Configuration/>
```

Common mistakes:

- The question `Type` in `RuntimeProperties` is `ListBox`, not `DropDown`.
- Manual values are newline-separated inside CDATA, each `Value` or `Display:Value`.

### Text Box (`text_box`)

- Status: **VERIFIED (real files)**, seen in 42 real files.
- Plugin: `AlteryxGuiToolkit.Questions.TextBox.QuestionTextBox`
- Engine: none. This is a GUI object with no `EngineSettings` element.
- Input anchors: none
- Output anchors: `Question` (184)

```xml
<Configuration/>
```

Common mistakes:

- Class name is `QuestionTextBox`.

### Tab (interface container) (`tab`)

- Status: **VERIFIED (real files)**, seen in 231 real files.
- Plugin: `AlteryxGuiToolkit.Questions.Tab.Tab`
- Engine: none. This is a GUI object with no `EngineSettings` element.
- Input anchors: none
- Output anchors: none
- Notes: Designer adds one Tab node at position 0,0 in every macro and app; questions nest under it in `RuntimeProperties`. The node has no Configuration element.

## In-Database

### Connect In-DB (`connect_indb`)

- Status: **VERIFIED (real files)**, seen in 15 real files.
- Plugin: `LockInGui.LockInInput.LockInInput`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInInput"`
- Input anchors: none
- Output anchors: `Output` (31)

```xml
<Configuration><Connection>{indb_connection_name}</Connection><Query>{sql}</Query></Configuration>
```

Common mistakes:

- `<Connection>` holds the *name* of a saved In-DB connection, not a connection string. Files also show raw `odbc:DSN=…`, which policy forbids.
- Put the WHERE clause and column list in `<Query>`; never `SELECT *` on a wide table.

### Filter In-DB (`filter_indb`)

- Status: **PARTLY VERIFIED**, seen in 9 real files.
- Plugin: `LockInGui.LockInFilter.LockInFilter`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInFilter"`
- Input anchors: `Input` (9)
- Output anchors: `False`, `True` (9)
- Anchors named in Alteryx's reference but not seen connected in any real file: `False`.

```xml
<Configuration><Mode>Simple</Mode><Simple><Field>{field}</Field><Operator>&gt;</Operator><Operands><Operand>{value}</Operand></Operands></Simple><ValidateBeforeRun value="True"/></Configuration>
```

Common mistakes:

- Only Simple mode was seen in files. The Custom-mode shape is UNVERIFIED; put custom predicates in the Connect In-DB query instead.
- Expressions are the database's SQL, not Alteryx functions.

### Formula In-DB (`formula_indb`)

- Status: **VERIFIED (real files)**, seen in 8 real files.
- Plugin: `LockInGui.LockInFormula.LockInFormula`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInFormula"`
- Input anchors: `Input` (9)
- Output anchors: `Output` (9)

```xml
<Configuration><ValidateBeforeRun value="True"/><FormulaFields><FormulaField field="{field}" type="{type}" expression="{sql_expression}"/></FormulaFields></Configuration>
```

Common mistakes:

- The expression is Snowflake SQL with double-quoted identifiers, not Alteryx formula syntax.
- Attribute order in files is `field`, `type`, `expression`; no `size`.

### Join In-DB (`join_indb`)

- Status: **VERIFIED (real files)**, seen in 6 real files.
- Plugin: `LockInGui.LockInJoin.LockInJoin`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInJoin"`
- Input anchors: `Left` (7), `Right` (7)
- Output anchors: `Output` (9)

```xml
<Configuration><JoinMode>INNER</JoinMode><JoinFields><JoinInfo connection="Left"><Field field="{left_key}"/></JoinInfo><JoinInfo connection="Right"><Field field="{right_key}"/></JoinInfo></JoinFields></Configuration>
```

Common mistakes:

- One `Output` anchor only; there are no unmatched outputs. Use `FULL` and test for nulls to find breaks.
- `JoinMode` values seen: `INNER`, `FULL`. `LEFT` and `RIGHT` are UNVERIFIED spellings.
- Both inputs must use the same In-DB connection.

### Summarize In-DB (`summarize_indb`)

- Status: **VERIFIED (real files)**, seen in 5 real files.
- Plugin: `LockInGui.LockInSummarize.LockInSummarize`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInSummarize"`
- Input anchors: `Input` (6)
- Output anchors: `Output` (6)

```xml
<Configuration><SummarizeFields><SummarizeField field="{group_field}" action="GroupBy" rename="{group_field}"/><SummarizeField field="{measure}" action="Sum" rename="sum_{measure}"/></SummarizeFields></Configuration>
```

Common mistakes:

- Only `GroupBy` and `Sum` were seen in files for the In-DB version; other actions are UNVERIFIED there.

### Select In-DB (`select_indb`)

- Status: **VERIFIED (real files)**, seen in 6 real files.
- Plugin: `LockInGui.LockInSelect.LockInSelect`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInSelect"`
- Input anchors: `Input` (6)
- Output anchors: `Output` (11)

```xml
<Configuration><OrderChanged value="False"/><CommaDecimal value="False"/><SelectFields><SelectField field="{field}" selected="True" rename="{new_name}"/><SelectField field="*Unknown" selected="False"/></SelectFields></Configuration>
```

Common mistakes:

- No type changes in the In-DB Select; cast in SQL or with Formula In-DB.

### Union In-DB (`union_indb`)

- Status: **VERIFIED (real files)**, seen in 6 real files.
- Plugin: `LockInGui.LockInUnion.LockInUnion`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInUnion"`
- Input anchors: `Input` (12)
- Output anchors: `Output` (10)
- Incoming connections carry `name="#1"`, `name="#2"`… on the `<Connection>` element.

```xml
<Configuration><Mode>ByName</Mode><FieldMode>All</FieldMode></Configuration>
```

Common mistakes:

- Incoming connections are named `#1`, `#2`… like the standard Union.
- `FieldMode` values seen: `All`, `Subset`.

### Sample In-DB (`sample_indb`)

- Status: **PARTLY VERIFIED**, seen in 1 real files.
- Plugin: `LockInGui.LockInSample.LockInSample`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInSample"`
- Input anchors: `Input` (1)
- Output anchors: `Output` (1)

```xml
<Configuration><Mode>First</Mode><N>{n}</N><Sort value="False"/></Configuration>
```

### Data Stream In (`stream_in`)

- Status: **VERIFIED (real files)**, seen in 3 real files.
- Plugin: `LockInGui.LockInStreamIn.LockInStreamIn`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInStreamIn"`
- Input anchors: `Input` (3)
- Output anchors: `Output` (3)

```xml
<Configuration><Connection>{indb_connection_name}</Connection><CreateMode>TempTable</CreateMode><Table/></Configuration>
```

Common mistakes:

- Only `TempTable` was seen in files. Codes for 'Create New Table' and 'Overwrite Table (Drop)' are UNVERIFIED.
- Uses the In-DB connection's Write driver, which is where the Snowflake Bulk Loader is configured.

### Data Stream Out (`stream_out`)

- Status: **VERIFIED (real files)**, seen in 3 real files.
- Plugin: `LockInGui.LockInStreamOut.LockInStreamOut`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInStreamOut"`
- Input anchors: `Input` (3)
- Output anchors: `Output` (3)

```xml
<Configuration><Sort value="False"/></Configuration>
```

Common mistakes:

- This is where data leaves Snowflake. Aggregate and filter before it.

### Write Data In-DB (`write_indb`)

- Status: **VERIFIED (real files)**, seen in 2 real files.
- Plugin: `LockInGui.LockInOutput.LockInOutput`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInOutput"`
- Input anchors: `Input` (2)
- Output anchors: `Output` (1)

```xml
<Configuration><FormatSpecificOptions/><Table>{table}</Table><CreateMode>Overwrite</CreateMode></Configuration>
```

Common mistakes:

- `CreateMode` codes seen in files: `Create` (Create New Table) and `Overwrite` (Overwrite Table (Drop)). The codes for Append Existing, Delete Data & Append and Create Temporary Table are UNVERIFIED.
- Update Rows, Delete Rows and Merge Tables are not documented for Snowflake.
- Not affected by 'Disable All Tools that Write Output'.

### Browse In-DB (`browse_indb`)

- Status: **PARTLY VERIFIED**, seen in 12 real files.
- Plugin: `LockInGui.LockInBrowse.LockInBrowse`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInBrowse"`
- Input anchors: `Input` (26)
- Output anchors: none
- Policy: Not allowed in the production profile.

```xml
<Configuration><FirstNRecords>100</FirstNRecords><UseCache value="False"/></Configuration>
```

Common mistakes:

- Saved files carry user-profile temp paths; never copy them.

### Dynamic Output In-DB (`dynamic_output_indb`)

- Status: **PARTLY VERIFIED**, seen in 2 real files.
- Plugin: `LockInGui.LockInDynamicOutput.LockInDynamicOutput`
- Engine: `EngineDll="LockInEngine.dll" EngineDllEntryPoint="AlteryxLockInDynamicOutput"`
- Input anchors: `Input` (2)
- Output anchors: `Output` (2)
- Notes: Emits the generated SQL as a record; useful as run evidence. The field-list separator inside `OutputFields` was not confirmed.

```xml
<Configuration><OutputFields>Query&#10;Connection Name&#10;</OutputFields></Configuration>
```

## Developer

### Run Command (`run_command`)

- Status: **VERIFIED (real files)**, seen in 11 real files.
- Plugin: `AlteryxBasePluginsGui.RunCommand.RunCommand`
- Engine: `EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxRunCommand"`
- Input anchors: `Input` (12)
- Output anchors: `Output` (11)
- Policy: Prohibited by policy.

### Python (`python`)

- Status: **VERIFIED (real files)**, seen in 8 real files.
- Plugin: `JupyterCode`
- Engine: `EngineDll="AlteryxJupyterPluginEngine.dll" EngineDllEntryPoint="AlteryxJupyter"`
- Input anchors: `Input` (6)
- Output anchors: `Output1` (7), `Output2`, `Output3`, `Output4`, `Output5`
- Anchors named in Alteryx's reference but not seen connected in any real file: `Output2`, `Output3`, `Output4`, `Output5`.
- Policy: Needs written approval; the validator fails it unless allow-listed.

### R (`r`)

- Status: **VERIFIED (real files)**, seen in 2 real files.
- Plugin: `AlteryxRPluginGui.R`
- Engine: `EngineDll="AlteryxRPluginEngine.dll" EngineDllEntryPoint="AlteryxR"`
- Input anchors: `Input` (3)
- Output anchors: `Output1` (1), `Output2`, `Output3`, `Output4`, `Output5`
- Anchors named in Alteryx's reference but not seen connected in any real file: `Output2`, `Output3`, `Output4`, `Output5`.
- Policy: Needs written approval; the validator fails it unless allow-listed.

### Download (`download`)

- Status: **VERIFIED (real files)**, seen in 36 real files.
- Plugin: `AlteryxConnectorGui.Download.Download`
- Engine: `EngineDll="AlteryxConnectorEngine.dll" EngineDllEntryPoint="AlteryxDownload"`
- Input anchors: `Input` (49)
- Output anchors: `Output` (56)
- Policy: Needs written approval; the validator fails it unless allow-listed.

## Recognised plugins outside the curated list

The validator recognises these plugin strings and anchor names, taken from Alteryx's tool reference and from real files. They have no template here, so generating them needs a golden template.

| Plugin | Inputs | Outputs | Source |
|---|---|---|---|
| `AdobeAnalytics` | none | Report, API Response | official-reference |
| `AlteryxBasePluginsGui.APIOutput.APIOutput` | Input | none | official-reference |
| `AlteryxBasePluginsGui.Arrange.Arrange` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.AutoField.AutoField` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.BasicDataProfile.BasicDataProfile` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.BlobConvert.BlobConvert` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.BlobInput.BlobInput` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.BlobOutput.BlobOutput` | Input | none | official-reference+real-file |
| `AlteryxBasePluginsGui.BlockUntilDone.BlockUntilDone` | Input | Output, Output2, Output3 | official-reference+real-file |
| `AlteryxBasePluginsGui.DateTime.DateTime` | Input, Action | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.Detour.Detour` | Input, Action | Left, Right | official-reference+real-file |
| `AlteryxBasePluginsGui.DetourEnd.DetourEnd` | Left, Right, Action | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.Directory.Directory` | Action | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.DynamicInput.DynamicInput` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.DynamicReplace.DynamicReplace` | Input, Expressions | Output, Counts | official-reference+real-file |
| `AlteryxBasePluginsGui.DynamicSelect.DynamicSelect` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.FieldInfo.FieldInfo` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.FuzzyMatch.FuzzyMatch` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.GenerateRows.GenerateRows` | Input, Question, Action | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.JSONBuild.JSONBuild` | Input | Output | official-reference |
| `AlteryxBasePluginsGui.JSONParse.JSONParse` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.JoinMultiple.JoinMultiple` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.MakeColumns.MakeColumns` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.MakeGroup.MakeGroup` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.MultiFieldFormula.MultiFieldFormula` | Input, Action | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.PearsonCorrelation.PearsonCorrelation` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.Rank.Rank` | Input | Output | official-reference |
| `AlteryxBasePluginsGui.RegEx.RegEx` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.RunningTotal.RunningTotal` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.TextToColumns.TextToColumns` | Input | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.Throttle.Throttle` | Input | Output | official-reference |
| `AlteryxBasePluginsGui.Tile.Tile` | Input, Action | Output | official-reference+real-file |
| `AlteryxBasePluginsGui.XMLParse.XMLParse` | Input | Output | official-reference+real-file |
| `AlteryxConnectorGui.AmazonS3Download.AmazonS3Download` | none | Output | official-reference+real-file |
| `AlteryxConnectorGui.AmazonS3Upload.AmazonS3Upload` | Input | none | official-reference+real-file |
| `AlteryxConnectorGui.MongoInput.MongoInput` | Action | Output | real-file |
| `AlteryxGuiToolkit.Condition.Condition` | Question | True Connection, False Connection, True Condition, False Condition | official-reference+real-file |
| `AlteryxGuiToolkit.Error.Error` | Question | none | official-reference+real-file |
| `AlteryxGuiToolkit.HtmlBox.HtmlBox` | none | none | official-reference+real-file |
| `AlteryxGuiToolkit.Questions.CheckBoxGroup.CheckBoxGroup` | none | Question | official-reference+real-file |
| `AlteryxGuiToolkit.Questions.DcmConnection.QuestionDcmConnection` | none | Question | official-reference |
| `AlteryxGuiToolkit.Questions.DropDownListBox.ListBox` | Question Input | Question | official-reference+real-file |
| `AlteryxGuiToolkit.Questions.FileBrowse.FileBrowse` | none | Question | official-reference+real-file |
| `AlteryxGuiToolkit.Questions.FolderBrowse.FolderBrowse` | none | Question | official-reference+real-file |
| `AlteryxGuiToolkit.Questions.Label.Label` | none | none | real-file |
| `AlteryxGuiToolkit.Questions.LabelGroup.LabelGroup` | none | none | real-file |
| `AlteryxGuiToolkit.Questions.Link.Link` | none | none | real-file |
| `AlteryxGuiToolkit.Questions.Map.Map` | none | Question | official-reference |
| `AlteryxGuiToolkit.Questions.NumericUpDown.NumericUpDown` | none | Question | official-reference+real-file |
| `AlteryxGuiToolkit.Questions.RadioButtonGroup.RadioButtonGroup` | none | Question | official-reference+real-file |
| `AlteryxGuiToolkit.Questions.Tree.Tree` | none | Question | official-reference |
| `AlteryxReportChartGui.AlteryxReportChartGui` | Input | Output | real-file |
| `AlteryxSpatialPluginsGui.Buffer.Buffer` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.CreatePoints.CreatePoints` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.Distance.Distance` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.FindNearest.FindNearest` | Targets, Universe | Matched, Unmatched | official-reference+real-file |
| `AlteryxSpatialPluginsGui.Generalize.Generalize` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.MakeGrid.MakeGrid` | Input | Output | official-reference |
| `AlteryxSpatialPluginsGui.MapInput.MapInput` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.PolyBuild.PolyBuild` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.PolySplit.PolySplit` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.ReportMap.ReportMap` | Input, Action | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.Smooth.Smooth` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.SpatialInfo.SpatialInfo` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.SpatialMatch.SpatialMatch` | Targets, Universe | Matched, Unmatched | official-reference+real-file |
| `AlteryxSpatialPluginsGui.SpatialProcess.SpatialProcess` | Input | Output | official-reference+real-file |
| `AlteryxSpatialPluginsGui.TradeArea.TradeArea` | Input | Output | official-reference+real-file |
| `AnaplanInput` | none | Output | official-reference |
| `AnaplanOutput` | Input | none | official-reference |
| `AutoInsightsUploader` | Input | none | official-reference |
| `AutoML` | Data | Model | real-file |
| `Barcode` | Input | Output | official-reference |
| `Base64_Encoder.yxmc` | Macro Input | Output | official-reference |
| `BoxInput` | none | Output | official-reference |
| `BoxOutput` | Input | none | official-reference |
| `BuildFeatures` | Input | Output | official-reference |
| `CalgaryLoadersGui.CalgaryLoader.CalgaryLoader` | Input | none | official-reference+real-file |
| `CalgaryPluginsGui.CalgaryCrossCount.CalgaryCrossCount` | none | Output | official-reference |
| `CalgaryPluginsGui.CalgaryCrossCountAppend.CalgaryCrossCountAppend` | Input | Output | official-reference |
| `CalgaryPluginsGui.CalgaryInput.CalgaryInput` | none | Output | official-reference+real-file |
| `CalgaryPluginsGui.CalgaryJoin.CalgaryJoin` | Input | Output | official-reference+real-file |
| `Classification` | Model | Model | official-reference |
| `Cleanse.yxmc` | Input2 | Output26 | official-reference |
| `CognitiveServicesTextAnalytics` | Input | StandardOutput | official-reference |
| `ConnectJsonBuilder` | TabularData | Json | real-file |
| `ConnectOutput` | T1 | none | real-file |
| `CountRecords.yxmc` | Input8 | Output9 | official-reference |
| `DataHealth` | Input | Scores, Report, Outliers | official-reference |
| `DataverseInput` | none | Output | official-reference |
| `DataverseOutput` | Input | Output | official-reference |
| `DateTimeNow` | none | DTN | official-reference+real-file |
| `Decision_Tree/Supporting_Macros/Decision_Tree.yxmc` | Input | Output, Reports, Interactive | official-reference |
| `FeatureTypes` | Input | Output | official-reference |
| `Fit` | Model | Model | official-reference+real-file |
| `FooterMacro.yxmc` | Report Layout | Output | official-reference |
| `GoogleAnalytics4Input` | none | Output1, Output2 | official-reference |
| `GoogleDriveInput` | none | Output | official-reference |
| `GoogleDriveOutput` | Input | none | official-reference |
| `HeatMap.yxmc` | Input | Output80 | official-reference |
| `ImageOutput` | Input | none | official-reference |
| `ImageProcessing` | Input, Optional | Output | official-reference |
| `ImageProfile` | Input | Output | official-reference |
| `ImageRecognition` | Training, Validation | ModelOutput, EvaluationMetrics, ModelReport | official-reference |
| `ImageTemplate` | Input | Output | official-reference |
| `ImageToText` | dataInput, templateInput | Output | official-reference |
| `Imputation_v3.yxmc` | Input | Output | official-reference |
| `Insights` | Input | none | real-file |
| `KeyValuePairExtraction` | Data, Keys | Output | official-reference |
| `LLMOverride` | none | ModelConfig | official-reference |
| `LLMOverride_1_0` | none | ModelConfig | real-file |
| `Legend_Builder.yxmc` | Input | Output | official-reference |
| `Legend_Splitter.yxmc` | Input | Output | official-reference |
| `Linear_Regression` | Input | Output | real-file |
| `LockInGui.LockInDynamicInput.LockInDynamicInput` | Input | Output | official-reference |
| `LockInGui.LockInMacroInput.LockInMacroInput` | none | Output | official-reference |
| `LockInGui.LockInMacroOutput.LockInMacroOutput` | Input | none | official-reference |
| `LockInGui.LockInTranspose.LockInTranspose` | Input | Output | official-reference |
| `Logistic_Regression/Supporting_Macros/Logistic_Regression.yxmc` | Input | Output, Reports, Interactive Report | official-reference |
| `Modeling` | Data | Model | official-reference+real-file |
| `MultiFieldBinning_v2.yxmc` | Input | Output | official-reference |
| `NamedEntityRecognition` | Data, Entities | Data, Model | official-reference |
| `Non_Overlapping_DT.yxmc` | Input | Output | official-reference |
| `OneDriveInput` | none | Output | official-reference |
| `OneDriveOutput` | Input | none | official-reference |
| `Optimization` | InputO, InputA, InputB, InputQ | Simple, Data, Interactive | official-reference |
| `Outlook_input` | none | Output | official-reference |
| `PDFInput` | Input | Output | official-reference |
| `PDFToText` | Data Input, Template Input | Output | official-reference |
| `PartOfSpeechTagger` | Input | Output | official-reference |
| `PlotlyCharting` | Input | Output | official-reference+real-file |
| `PortfolioPluginsGui.ComposerImage.PortfolioComposerImage` | Input, Action | Output | official-reference+real-file |
| `PortfolioPluginsGui.ComposerLayout.PortfolioComposerLayout` | Input | Output | official-reference+real-file |
| `PortfolioPluginsGui.ComposerOverlay.Overlay` | Input | Output | official-reference+real-file |
| `PortfolioPluginsGui.ComposerRender.PortfolioComposerRender` | Input | none | official-reference+real-file |
| `PortfolioPluginsGui.ComposerTable.PortfolioComposerTable` | Input | Output | official-reference+real-file |
| `PortfolioPluginsGui.ComposerText.PortfolioComposerText` | Input | Output | official-reference+real-file |
| `PortfolioPluginsGui.Email.Email` | Input | none | official-reference+real-file |
| `PowerAutomate` | Input | Output | official-reference |
| `PowerBIOutput` | Input | Output | official-reference |
| `Predict` | Data, Model | PredictedData | official-reference+real-file |
| `Predictive Tools\AB_Analysis.yxmc` | Controls, Treatments, Performance Data | Output, External, Grouped Data, Interactive Report | official-reference |
| `Predictive Tools\AB_Controls.yxmc` | Data, Treatments | Controls, Assignment | official-reference |
| `Predictive Tools\AB_Treatments.yxmc` | Data Input | Data Output, Report Output | official-reference |
| `Predictive Tools\AB_Trend.yxmc` | Input | Output | official-reference |
| `Predictive Tools\ARIMA.yxmc` | Input | Output, Report, Interactive | official-reference |
| `Predictive Tools\Append_Cluster.yxmc` | First Input, Second Input | Output | official-reference |
| `Predictive Tools\Association_Analysis.yxmc` | Data Input | Output, Correlation Matrix | official-reference |
| `Predictive Tools\Boosted_Model.yxmc` | Input | Output, Report | official-reference |
| `Predictive Tools\ContingencyTable.yxmc` | Input | Data, Report, Interactive Pivot | official-reference |
| `Predictive Tools\Count_Regression.yxmc` | Input | Output, Reports | official-reference |
| `Predictive Tools\Create_Samples.yxmc` | Input | Estimation, Validation, Holdout | official-reference |
| `Predictive Tools\Distribution_Analysis.yxmc` | Input | Output | official-reference |
| `Predictive Tools\ETS.yxmc` | Input | Output, Report, Interactive | official-reference |
| `Predictive Tools\Field_Summary_Report.yxmc` | Input | Output, Reports, Interactive | official-reference |
| `Predictive Tools\Find_Nearest_Neighbors.yxmc` | Data, Query | Neighbors, Measures | official-reference |
| `Predictive Tools\Forest_Model.yxmc` | Input | Output, Reports | official-reference |
| `Predictive Tools\Frequency.yxmc` | Input | Data, Report, Interactive | official-reference |
| `Predictive Tools\Gamma_Regression.yxmc` | Input | Output, Reports | official-reference |
| `Predictive Tools\Heat_Plot.yxmc` | Input | Output | official-reference |
| `Predictive Tools\Histogram.yxmc` | Input | Output | official-reference |
| `Predictive Tools\K-Centroids_Cluster_Analysis.yxmc` | Data Input | Output, Reports | official-reference |
| `Predictive Tools\K-Centroids_Diagnostics.yxmc` | Data Input | Reports | official-reference |
| `Predictive Tools\Lift_Chart.yxmc` | Left Input, Right Input | Output | official-reference |
| `Predictive Tools\Linear_Regression.yxmc` | Input | Output, Reports, Interactive Report | official-reference |
| `Predictive Tools\MB_Affinity.yxmc` | Input | Output | official-reference |
| `Predictive Tools\MB_Inspect.yxmc` | Input | Output, Report | official-reference |
| `Predictive Tools\MB_Rules.yxmc` | Input | Output, Report | official-reference |
| `Predictive Tools\Model Comparison.yxmc` | Data, Models | error_measures, predictions, Report | official-reference |
| `Predictive Tools\Naive_Bayes.yxmc` | Input | Object, Report | official-reference |
| `Predictive Tools\Nested_Test.yxmc` | Left Input, Center Input, Right Input | Output | official-reference |
| `Predictive Tools\NetworkViz.yxmc` | Nodes, Edges | Data, Interactive | official-reference |
| `Predictive Tools\Neural_Network.yxmc` | Input | Output, Report | official-reference |
| `Predictive Tools\Oversample_Field.yxmc` | Input | Output | official-reference |
| `Predictive Tools\Plot_of_Means.yxmc` | Data Input | Graph Output | official-reference |
| `Predictive Tools\Principal_Components.yxmc` | Data Input | Output, Reports | official-reference |
| `Predictive Tools\SVM_v2.yxmc` | Input | Output, Report | official-reference |
| `Predictive Tools\Scatterplot.yxmc` | Data Input | Scater | official-reference |
| `Predictive Tools\Spline_Model.yxmc` | Input | Output, Report | official-reference |
| `Predictive Tools\Stepwise.yxmc` | Left Input, Right Input | Output, Reports | official-reference |
| `Predictive Tools\TS_Compare.yxmc` | Left Input, Right Input | Output, Report, Interactive | official-reference |
| `Predictive Tools\TS_Covariate_Forecast.yxmc` | Left, Right | Output, Report, Interactive | official-reference |
| `Predictive Tools\TS_Forecast.yxmc` | Input | Output, Report, Interactive Viz | official-reference |
| `Predictive Tools\TS_Plot.yxmc` | Input | Output, Interactive | official-reference |
| `Predictive Tools\Test_of_Means.yxmc` | Input | Data, Report | official-reference |
| `Predictive Tools\TimeSeriesFiller.yxmc` | Unfilled Input | Filled Output | official-reference |
| `Predictive Tools\Violin_Plot.yxmc` | Data Input | Graph Output | official-reference |
| `Prompt` | Model, Input | Output | official-reference |
| `Prompt_1_0` | Input, Model | Output | real-file |
| `RandomRecords.yxmc` | Input | Output | official-reference |
| `Regression` | Model | Model | official-reference+real-file |
| `ReportHeader` | Report Layout | Output13 | real-file |
| `ReportHeader\Supporting_Macros\RHEngine.yxmc` | Report Layout | Output13 | official-reference |
| `SalesforceInput` | none | Output | official-reference |
| `SalesforceOutput` | Input | none | official-reference |
| `Score` | Data, Model | Output | official-reference |
| `SelectRecords.yxmc` | Input | Output | official-reference |
| `Sentiment` | Input | Output | official-reference |
| `ServiceNowInput` | none | Output | official-reference |
| `SharePointInput` | none | Output | official-reference |
| `SharepointOutput` | Input | none | official-reference |
| `SimSampling` | SampleData, SimulationData | Data | official-reference |
| `SimSummary` | Field Input | Data, Report, Interactive | official-reference |
| `SpearmanCorrCoeff.yxmc` | Field Selection | Output16 | official-reference |
| `SunScoring` | Model, Validation, Simulation | Data | official-reference |
| `TableauInput` | none | Output1, Output2, Output3 | official-reference |
| `TableauOutput` | Input | Output | official-reference |
| `TextClassification` | Training, Validation | Model, Evaluation | official-reference |
| `TextPreProcessing` | Input, Stopwords | Output | official-reference |
| `TextSummary` | Data | Summary | official-reference |
| `TopicModel` | Input | Data, Report, Model | official-reference |
| `Transformation` | Model | Model | official-reference+real-file |
| `VisualLayout` | Input | Output | official-reference+real-file |
| `WeightedAvg.yxmc` | Input | Output | official-reference |
| `WordCloud` | imageInput, textInput | Output | official-reference |
| `ZeroShotTextClassification` | Data, Labels | Data | official-reference |
| `azure_data_lake_input` | none | Output | official-reference |
| `azure_data_lake_output` | Input | none | official-reference |
| `field_sorter` | Input | Output | real-file |
| `import_geotiff` | none | Output | real-file |
| `marketo-append` | Input | Output | official-reference |
| `marketo-input` | none | Output | official-reference |
| `marketo-output` | Input1 | none | official-reference |
