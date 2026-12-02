# Workflow XML anatomy

How a `.yxmd`, `.yxmc` or `.yxwz` file is put together, and the rules a generator must follow. Shapes here match Designer-saved files (see `SOURCES.md`). For per-tool `Configuration` shapes use `tool-catalog.md`. The checklist at the end of this page is what to run through when changing a file a person built.

## File types

| Extension | What | Differences from a workflow |
|---|---|---|
| `.yxmd` | Standard workflow | none |
| `.yxmc` | Macro | Macro Input/Output and interface tools; `RuntimeProperties` with `ModuleType` `Macro` |
| `.yxwz` | Analytic app | interface tools; `RuntimeProperties` with `ModuleType` `Wizard` |
| `.yxzp` | Package | a zip of a workflow plus its assets. Never generate one: Designer builds it from Options → Export Workflow. |

All three XML types are UTF-8 and share one schema.

## Document skeleton

```xml
<?xml version="1.0"?>
<AlteryxDocument yxmdVer="2025.1" RunE2="T">
  <Nodes>
    <Node ToolID="1"> … </Node>
  </Nodes>
  <Connections>
    <Connection> … </Connection>
  </Connections>
  <Properties>
    …
  </Properties>
</AlteryxDocument>
```

- `yxmdVer` must be at or below the Designer version that will open the file. Set it in `scripts/site_profile.json` (`target_yxmd_ver`). Lowering it by hand on a file saved by a newer Designer usually works but is not guaranteed; generate at the right version instead.
- `RunE2="T"` selects the AMP engine. Files saved by Designer 2023.2 and later carry it. Keep it in step with `<RunWithE2>` under `Properties`. Macros read only the root attribute.
- `Nodes`, `Connections` and `Properties` are siblings under the root, in that order.

## A node

```xml
<Node ToolID="6">
  <GuiSettings Plugin="AlteryxBasePluginsGui.Filter.Filter">
    <Position x="342" y="327" />
  </GuiSettings>
  <Properties>
    <Configuration>
      <Expression>[status] = "ACTIVE"</Expression>
      <Mode>Custom</Mode>
    </Configuration>
    <Annotation DisplayMode="0">
      <Name />
      <AnnotationText>Filter: active accounts only</AnnotationText>
      <DefaultAnnotationText />
      <Left value="False" />
    </Annotation>
  </Properties>
  <EngineSettings EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxFilter" />
</Node>
```

| Part | Rule |
|---|---|
| `ToolID` | Positive integer, unique across the whole document, including nodes inside containers. |
| `GuiSettings/@Plugin` | The Designer-side identity. Take it from the catalog. It is not derivable from the engine entry point and vice versa (Summarize is in the *Spatial* plugin set). |
| `Position` | Canvas coordinates. Containers, comments and interface tools also carry `width` and `height`. |
| `Configuration` | Tool-specific. Copy the shape from the catalog. |
| `Annotation` | `AnnotationText` is what shows on the canvas. `Name` is the tool's annotation name; on the original engine non-empty names must be unique. `DefaultAnnotationText` is written by Designer. |
| `EngineSettings` | The runtime identity. Absent on GUI-only objects (Tool Container, Comment, interface questions, Action). |
| Macro call | `<GuiSettings>` has no `Plugin`; `<EngineSettings Macro="relative\path.yxmc" />`. Anchor names on the caller are the macro's Macro Input / Macro Output `<Name>` values. |

Tools must be found by walking root `Nodes` and nested `ChildNodes`. A `<Node>` element inside a tool's data is not a tool; one real file has exactly that.

## Containers

```xml
<Node ToolID="2">
  <GuiSettings Plugin="AlteryxGuiToolkit.ToolContainer.ToolContainer">
    <Position x="53" y="278" width="284" height="272" />
  </GuiSettings>
  <Properties>
    <Configuration>
      <Caption>01 Inputs</Caption>
      <Style TextColor="#1f4e79" FillColor="#deeaf6" BorderColor="#1f4e79" Transparency="25" Margin="25" />
      <Disabled value="False" />
      <Folded value="False" />
    </Configuration>
    <Annotation DisplayMode="0"><Name /><DefaultAnnotationText /><Left value="False" /></Annotation>
  </Properties>
  <ChildNodes>
    <Node ToolID="3"> … </Node>
  </ChildNodes>
</Node>
```

- `ChildNodes` comes after `</Properties>`.
- A container is not a connection namespace. Connections between contained tools still live in the root `Connections` block and still use document-wide ToolIDs.
- Containers nest: put a container node inside another's `ChildNodes`.
- A Control Container (`AlteryxGuiToolkit.ControlContainer.ControlContainer`) has the same shape plus `SuppressErrorsDesignTime`, `SuppressErrorsRunTime` and an `EngineSettings` element (`AlteryxCtrlContainer`). It is AMP only, takes an optional `Control` input, and In-DB connections cannot cross its boundary.

## Connections

```xml
<Connections>
  <Connection>
    <Origin ToolID="6" Connection="True" />
    <Destination ToolID="7" Connection="Input" />
  </Connection>
  <Connection name="#1">
    <Origin ToolID="7" Connection="Output" />
    <Destination ToolID="9" Connection="Input" />
  </Connection>
</Connections>
```

- The `Connection` attribute on each end is an anchor name. Anchors are tool-specific; see the catalog. The ones generators get wrong most: Filter `True`/`False`; Join in `Left`/`Right`, out `Join`/`Left`/`Right`; Unique `Unique`/`Duplicates`; Append Fields and Find Replace `Targets`/`Source`; Join In-DB a single `Output`.
- Multi-input tools (Union, Union In-DB, Join Multiple, Test) take every input on the `Input` anchor and tell them apart by `name="#1"`, `name="#2"` on the `<Connection>`. The tool's configuration refers to those names (Union `OutputOrder`, Test `<Connection>`).
- Interface wiring uses named connections too: question → Action on `Question`, Action → target tool on `Action`.
- `Wireless="True"` is presentation only.
- An empty graph is `<Connections />`.

## Workflow properties

```xml
<Properties>
  <Memory default="True" />
  <GlobalRecordLimit value="0" />
  <TempFiles default="True" />
  <Annotation on="True" includeToolName="False" />
  <ConvErrorLimit value="10" />
  <ConvErrorLimit_Stop value="True" />
  <CancelOnError value="True" />
  <DisableBrowse value="True" />
  <EnablePerformanceProfiling value="False" />
  <RunWithE2 value="True" />
  <DisableAllOutput value="False" />
  <ShowAllMacroMessages value="False" />
  <ShowConnectionStatusIsOn value="True" />
  <ShowConnectionStatusOnlyWhenRunning value="True" />
  <ZoomLevel value="0" />
  <LayoutType>Horizontal</LayoutType>
  <Constants> … </Constants>
  <MetaInfo> … </MetaInfo>
  <Events><Enabled value="True" /></Events>
  <RuntimeProperties> … </RuntimeProperties>   <!-- macros and apps only -->
</Properties>
```

| Element | Designer label | Production value |
|---|---|---|
| `CancelOnError` | Cancel Running Workflow on Error | `True`, so a failed Test stops the run |
| `DisableBrowse` | Disable All Browse Tools | `True` |
| `ConvErrorLimit_Stop` | Stop Processing When Limit is Reached | `True` |
| `RunWithE2` | Use AMP Engine | `True` |
| `DisableAllOutput` | Disable All Tools that Write Output | `False`. It only covers Output Data, Email and Amazon S3 Upload; In-DB writes still happen. |
| `LayoutType` | Layout Direction | `Horizontal`. Omitted means Vertical. |
| `GlobalRecordLimit` | Record Limit for All Inputs | `0` (no limit) |

`MetaInfo` (Workflow Configuration → Meta Info) holds `Name`, `Description`, `Author`, `Company`, `Copyright`, `DescriptionLink` and palette fields. Designer adds `WorkflowId` and `Telemetry` on first save; do not generate or rewrite them.

User constants:

```xml
<Constants>
  <Constant>
    <Namespace>User</Namespace>
    <Name>as_of_date</Name>
    <Value>2026-10-31</Value>
    <IsNumeric value="False" />
  </Constant>
</Constants>
```

Reference them as `%User.as_of_date%` (text substitution, in paths and inside quoted strings) or `[User.as_of_date]` (in expressions). Mark numeric ones `IsNumeric="True"`.

Events (email on error) have no verified XML here. Configure them in Designer; see the golden-template request.

## Cached metadata: emit or omit

Designer stores each tool's output schema under the node:

```xml
<MetaInfo connection="Output">
  <RecordInfo>
    <Field name="acct_id" size="20" source="TextInput:" type="V_String" />
  </RecordInfo>
</MetaInfo>
```

`connection` names the output anchor (a Join has three blocks). This is a cache. The Engine does not need it and does not write it back.

Policy for generated files: **omit it**. Wrong metadata is worse than none, because Designer shows stale field lists until the next refresh. `ayx_build.py` never emits it. Designer rebuilds it when the file is opened; saving then writes it. That is one reason the build loop ends with open → run → re-save.

When editing a file a person built, leave existing metadata alone and tell them it may be stale after a schema-changing edit.

## Escaping

Write XML with a library (lxml), never by string concatenation.

| Where | What happens |
|---|---|
| Element text (`<Expression>`, `<Query>`, `<Value>`) | `<` → `&lt;`, `&` → `&amp;`. Quotes stay as they are. |
| Attributes (`FormulaField/@expression`) | also `"` → `&quot;`, and a newline → `&#10;` |
| Newline-bearing values Designer wraps in CDATA | `ControlParams` on a batch-macro caller; `Manual_Values` on a Drop Down question |

An unescaped `<` or `&` inside an expression is the classic hand-written failure: the file stops being XML.

## Macros (`.yxmc`)

A macro is a workflow plus:

- a Tab node (`AlteryxGuiToolkit.Questions.Tab.Tab`, position 0,0, no `Configuration`), which Designer always adds;
- Macro Input and Macro Output tools, whose `<Name>` becomes the caller's anchor name;
- optional interface questions and Action tools;
- `RuntimeProperties` under root `Properties`.

```xml
<RuntimeProperties>
  <Actions>
    <NoCondition>
      <Type>NoCondition</Type>
      <Description>(Always Run)</Description>
      <True>
        <Action>
          <Type>UpdateValue</Type>
          <Description />
          <ToolId value="10" />                    <!-- the Action tool -->
          <Mode>Simple</Mode>
          <Variable />
          <Replace value="True" />
          <ReplaceText>1900-01-01</ReplaceText>     <!-- text to replace in the target value -->
          <Destination>7/Expression</Destination>   <!-- target ToolID / path under its Configuration -->
        </Action>
      </True>
    </NoCondition>
  </Actions>
  <Questions>
    <Question>
      <Type>Tab</Type><Description>Questions</Description><Name>Tab (1)</Name><ToolId value="1" />
      <Questions>
        <Question><Type>ControlParam</Type><Description>As-of date</Description><Name>Control Parameter (3)</Name><ToolId value="3" /></Question>
        <Question><Type>MacroInput</Type><Description>Macro Input (5)</Description><Name>Macro Input (5)</Name><ToolId value="5" /></Question>
        <Question><Type>MacroOutput</Type><Description>Macro Output (9)</Description><Name>Macro Output (9)</Name><ToolId value="9" /></Question>
      </Questions>
    </Question>
  </Questions>
  <ModuleType>Macro</ModuleType>
  <MacroCustomHelp value="False" />
  <MacroDynamicOutputFields value="False" />
  <MacroImageStd value="39" />
  <MacroInputs />
  <MacroOutputs />
  <BatchMacro>                                      <!-- present only when a Control Parameter exists -->
    <OutputMode>AllSame</OutputMode>
    <ControlParams>
      <ControlParam><Name>Control Parameter (3)</Name><Description>As-of date</Description></ControlParam>
    </ControlParams>
  </BatchMacro>
  <Wiz_CustomHelp value="False" /> <Wiz_CustomGraphic value="False" /> <Wiz_ShowOutput value="True" />
  <Wiz_OpenOutputTools><Tool ToolId="9" Selected="True" /></Wiz_OpenOutputTools>
  <Wiz_OutputMessage /> <Wiz_NoOutputFilesMessage /> <Wiz_ChainRunWizard />
</RuntimeProperties>
```

Rules:

- Interface nodes (Control Parameter, Date, Drop Down, Text Box, Action) have an empty `<Configuration/>`. Their meaning is entirely in `RuntimeProperties`.
- Every `ToolId` in `RuntimeProperties`, every `Wiz_OpenOutputTools` entry and the leading number of every `Destination` must be a real ToolID. Renumbering a tool without updating these breaks the macro silently.
- Each question also appears in root `Constants` with `Namespace` `Question`. A control parameter's constant name is prefixed: `ControlParam.Control Parameter (3)`.
- Action types seen in real files: `UpdateValue` (229), `UpdateValueFormula` (73), `Dynamic` (44), `UpdateRawXml` (31), `Error` (22), `ReverseFieldMap` (7), `UpdateInput`, `UpdateSelect`, `DeleteTool` (2 each). The builder emits `UpdateValue` with replace-a-specific-string only.
- `BatchMacro/OutputMode` values seen: `AllSame`, `AutoByName`.
- Iterative macros have no verified template here. Request a golden template before generating one.

The calling workflow:

```xml
<Node ToolID="7">
  <GuiSettings><Position x="542" y="327" /></GuiSettings>
  <Properties>
    <Configuration>
      <Value name="ControlParams"><![CDATA[Control Parameter (3)=as_of_date
]]></Value>
    </Configuration>
    <Annotation DisplayMode="0"> … </Annotation>
  </Properties>
  <EngineSettings Macro="calc_mtd_accrual_batch_v1.yxmc" />
</Node>
```

The control stream connects to the anchor `Control`. Data connects to the Macro Input names.

## Analytic apps (`.yxwz`)

Same as a macro without Macro Input/Output, with `<ModuleType>Wizard</ModuleType>` and `MacroImageStd` 0. Question shapes:

```xml
<Question><Type>Date</Type><Description>As-of date</Description><Name>as_of_date</Name><ToolId value="3" /></Question>

<Question>
  <Type>ListBox</Type>                                  <!-- a Drop Down is a ListBox -->
  <Description>Parallel rate shock</Description><Name>scenario_bps</Name><ToolId value="4" />
  <Multiple value="False" /><Default /><Mode>Manual</Mode>
  <Manual_Values><![CDATA[Base (0 bp):0
Up 200 bp:200
]]></Manual_Values>                                    <!-- one per line: Value, or Display:Value -->
</Question>

<Question>
  <Type>TextBox</Type><Description>…</Description><Name>…</Name><ToolId value="…" />
  <Default /><Password value="False" /><Multiline value="False" /><Hidden value="False" />
</Question>
```

Two ways to use an answer:

1. Reference `%Question.<name>%` in an expression, path or data cell. The matching `Question` constant's `<Value>` is the design-time default, so the app also runs as a plain workflow in Designer.
2. Wire the question through an Action that rewrites a tool setting.

Prefer the first: it has no hidden `Destination` path to keep in step.

From the command line an app takes its answers from a values file: `AlteryxEngineCmd.exe App.yxwz AppValues.xml`, where the file is `<WizardValues><Value name='as_of_date'>2026-10-31</Value></WizardValues>`.

## Checklist before saving

When editing an existing file, first note every ToolID you will touch and search for it in connections, `RuntimeProperties` (`ToolId`, `Destination`, `Wiz_OpenOutputTools`) and root `Constants`; change nothing you were not asked to change, including positions, metadata and the engine flags.


- ToolIDs unique document-wide.
- Every connection end points to a real ToolID and a real anchor for that tool.
- Named connections match what configurations refer to.
- `RunE2` and `RunWithE2` agree.
- `LayoutType` is Horizontal.
- No cached metadata, no `WorkflowId`, no Designer temp paths.
- For macros and apps: `RuntimeProperties`, root `Constants` and interface nodes agree on ToolIDs and names.

`scripts/ayx_validate.py` checks all of these.
