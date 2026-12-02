"""Build Alteryx workflows (.yxmd), macros (.yxmc) and analytic apps (.yxwz) from verified parts.

Every plugin string, engine entry point and anchor comes from catalog.json; every
Configuration shape below is copied from Designer-saved files. Nothing is invented:
an unknown tool, an unknown anchor or an unverified option raises BuildError.

    from ayx_build import Workflow, cfg

    wf = Workflow("fin_demo_build_v1", author="Example team", description="Demo")
    wf.header(purpose="...", owner="...", inputs="...", outputs="...", schedule="...",
              controls="...", euc_id="...", change_log=["2026-12-01 v1 initial build"])
    inputs = wf.container("01 Inputs", style="input")
    src = inputs.add("text_input", cfg.text_input(["acct_id", "bal_usd"], [["A1", "100.00"]]), note="Input: sample balances")
    typed = inputs.add("select", cfg.select([("acct_id", "V_String", 20), ("bal_usd", "FixedDecimal", "19.2")]), note="Select: set types")
    wf.connect(src, typed)
    wf.save("fin_demo_build_v1.yxmd")

Generated files carry no cached field metadata (node MetaInfo). Designer rebuilds it
when the file is opened, which is why the last step is always: open, run, re-save.
"""
from __future__ import annotations

import re
from itertools import permutations
from pathlib import Path

from lxml import etree

import ayx_catalog
import ayx_layout

E = etree.Element
SUB = etree.SubElement


class BuildError(Exception):
    pass


FIELD_TYPES = {
    "Bool", "Byte", "Int16", "Int32", "Int64", "FixedDecimal", "Float", "Double", "String", "WString",
    "V_String", "V_WString", "Date", "Time", "DateTime", "Blob", "SpatialObj",
}
# Option values observed in Designer-saved files. Anything else is unverified.
VERIFIED = {
    "summarize_action": {"GroupBy", "Sum", "Count", "CountNonNull", "CountDistinct", "CountDistinctNonNull", "CountBlank", "CountNonBlank",
                         "Min", "Max", "Avg", "First", "Last", "Median", "StdDev", "Percentile", "Concat"},
    "summarize_indb_action": {"GroupBy", "Sum"},
    "test_type": {"ExpAll", "RecCountValue"},
    "message_when": {"First", "Filter", "Last", "All"},
    "message_type": {"Message", "Warning", "Error", "ErrorStop"},
    "message_priority": {"Normal", "Medium", "High"},
    "union_error_mode": {"Warning", "Ignore", "Error"},
    "sample_mode": {"First", "Last", "Skip", "Sample"},
    "join_indb_mode": {"INNER", "FULL"},
    "write_indb_mode": {"Create", "Overwrite"},
    "stream_in_mode": {"TempTable"},
    "multi_row_other": {"Empty", "NULL", "Nearest"},
    "cross_tab_method": {"Sum", "First", "Concat", "Avg", "Count"},
    "cartesian": {"Error", "Allow"},
}
CONTAINER_STYLES = {
    # caption colours follow references/bank-standards.md
    "input": {"TextColor": "#1f4e79", "FillColor": "#deeaf6", "BorderColor": "#1f4e79"},
    "prep": {"TextColor": "#314c4a", "FillColor": "#ecf2f2", "BorderColor": "#314c4a"},
    "logic": {"TextColor": "#3f3f76", "FillColor": "#e7e6f7", "BorderColor": "#3f3f76"},
    "control": {"TextColor": "#9c0006", "FillColor": "#ffe5e5", "BorderColor": "#9c0006"},
    "output": {"TextColor": "#375623", "FillColor": "#e2efda", "BorderColor": "#375623"},
    "default": {"TextColor": "#314c4a", "FillColor": "#ecf2f2", "BorderColor": "#314c4a"},
}
SECRET_RX = re.compile(r"(?i)(pwd|password|passwd|secret|token|api[_-]?key|private[_-]?key)\s*=|odbc:|oci:|DSN=|snowbl:")
ABS_PATH_RX = re.compile(r"(?i)^([a-z]:[\\/]|\\\\|/(users|home|mnt|var)/)")


def _check(value: str, family: str, force: bool = False) -> str:
    if value not in VERIFIED[family] and not force:
        raise BuildError(
            f"'{value}' is not a verified value for {family} (verified: {sorted(VERIFIED[family])}). "
            "Harvest it from a golden template, then pass force=True or extend VERIFIED."
        )
    return value


def _val(parent, tag: str, value) -> etree._Element:
    el = SUB(parent, tag)
    el.set("value", "True" if value is True else "False" if value is False else str(value))
    return el


def _text(parent, tag: str, text=None) -> etree._Element:
    el = SUB(parent, tag)
    if text is not None and text != "":
        el.text = str(text)
    return el


def _safe_relative_path(path: str) -> str:
    if ABS_PATH_RX.search(path) or SECRET_RX.search(path):
        raise BuildError(
            f"Refusing path or connection '{path[:40]}…': use a relative path, %Engine.WorkflowDirectory%, a user constant, "
            "or a DCM / named In-DB connection. Raw connection strings and absolute paths are never generated."
        )
    return path


def _select_fields(parent, fields, unknown: bool):
    sf = SUB(parent, "SelectFields")
    for f in fields:
        if isinstance(f, str):
            f = (f,)
        name = f[0]
        typ = f[1] if len(f) > 1 else None
        size = f[2] if len(f) > 2 else None
        rename = f[3] if len(f) > 3 else None
        selected = f[4] if len(f) > 4 else True
        el = SUB(sf, "SelectField", field=name, selected="True" if selected else "False")
        if rename:
            el.set("rename", rename)
        if typ:
            if typ not in FIELD_TYPES:
                raise BuildError(f"Unknown field type '{typ}'.")
            el.set("type", typ)
        if size is not None:
            el.set("size", str(size))
    SUB(sf, "SelectField", field="*Unknown", selected="True" if unknown else "False")
    return sf


class cfg:
    """Configuration builders. Each returns a <Configuration> element in a verified shape."""

    # ---------------------------------------------------------------- in/out
    @staticmethod
    def text_input(fields: list[str], rows: list[list]) -> etree._Element:
        c = E("Configuration")
        _val(c, "NumRows", len(rows))
        fs = SUB(c, "Fields")
        for f in fields:
            SUB(fs, "Field", name=f)
        data = SUB(c, "Data")
        for row in rows:
            if len(row) != len(fields):
                raise BuildError(f"Text Input row has {len(row)} cells for {len(fields)} fields: {row}")
            r = SUB(data, "r")
            for cell in row:
                _text(r, "c", None if cell is None else cell)
        return c

    @staticmethod
    def input_file(path: str, fmt: str = "csv") -> etree._Element:
        path = _safe_relative_path(path)
        c = E("Configuration")
        SUB(c, "Passwords")
        if fmt == "csv":
            f = SUB(c, "File", OutputFileName="", RecordLimit="", SearchSubDirs="False", FileFormat="0")
            f.text = path
            o = SUB(c, "FormatSpecificOptions")
            for tag, v in [("CodePage", "65001"), ("Delimeter", ","), ("IgnoreErrors", "False"), ("FieldLen", "254"),
                           ("AllowShareWrite", "False"), ("HeaderRow", "True"), ("IgnoreQuotes", "DoubleQuotes"), ("ImportLine", "1")]:
                _text(o, tag, v)
        elif fmt == "yxdb":
            f = SUB(c, "File", OutputFileName="", FileFormat="19", SearchSubDirs="False", RecordLimit="")
            f.text = path
            SUB(c, "FormatSpecificOptions")
        else:
            raise BuildError(f"Input format '{fmt}' has no verified template (verified: csv, yxdb). Database inputs need a DCM golden template.")
        return c

    @staticmethod
    def output_file(path: str, fmt: str = "csv") -> etree._Element:
        path = _safe_relative_path(path)
        c = E("Configuration")
        if fmt == "csv":
            f = SUB(c, "File", MaxRecords="", FileFormat="0")
            f.text = path
            SUB(c, "Passwords")
            _text(c, "Disable", "False")
            o = SUB(c, "FormatSpecificOptions")
            for tag, v in [("LineEndStyle", "CRLF"), ("Delimeter", ","), ("ForceQuotes", "False"), ("HeaderRow", "True"),
                           ("CodePage", "65001"), ("WriteBOM", "True"), ("SuppressBlankFile", "False")]:
                _text(o, tag, v)
        elif fmt == "yxdb":
            f = SUB(c, "File", MaxRecords="", FileFormat="19")
            f.text = path
            SUB(c, "Passwords")
            _text(c, "Disable", "False")
            o = SUB(c, "FormatSpecificOptions")
            for tag, v in [("WriteCompatibleVersion", "False"), ("NoSpatialIndex", "False"), ("SaveSource", "True"), ("SuppressBlankFile", "False")]:
                _text(o, tag, v)
        else:
            raise BuildError(f"Output format '{fmt}' has no verified template (verified: csv, yxdb). Database outputs need a DCM golden template.")
        _val(c, "MultiFile", False)
        return c

    # ----------------------------------------------------------- preparation
    @staticmethod
    def select(fields, unknown: bool = False) -> etree._Element:
        """fields: (name, type, size, rename, selected) tuples; trailing items optional. unknown=False drops unlisted fields."""
        c = E("Configuration")
        _val(c, "OrderChanged", False)
        _val(c, "CommaDecimal", False)
        _select_fields(c, fields, unknown)
        return c

    @staticmethod
    def filter(expression: str) -> etree._Element:
        c = E("Configuration")
        _text(c, "Expression", expression)
        _text(c, "Mode", "Custom")
        return c

    @staticmethod
    def formula(fields) -> etree._Element:
        """fields: (field, expression, type, size) tuples. Expressions are escaped by the XML writer."""
        c = E("Configuration")
        ff = SUB(c, "FormulaFields")
        for field, expression, typ, size in fields:
            if typ not in FIELD_TYPES:
                raise BuildError(f"Unknown field type '{typ}'.")
            SUB(ff, "FormulaField", expression=expression, field=field, size=str(size), type=typ)
        return c

    @staticmethod
    def multi_row_formula(new_field: str, typ: str, size, expression: str, group_by=(), other_rows: str = "NULL") -> etree._Element:
        c = E("Configuration")
        _val(c, "UpdateField", False)
        _text(c, "UpdateField_Name")
        _text(c, "CreateField_Name", new_field)
        _text(c, "CreateField_Type", typ)
        _text(c, "CreateField_Size", size)
        _text(c, "OtherRows", _check(other_rows, "multi_row_other"))
        _val(c, "NumRows", 1)
        _text(c, "Expression", expression)
        g = SUB(c, "GroupByFields")
        for f in group_by:
            SUB(g, "Field", field=f)
        return c

    @staticmethod
    def sort(fields) -> etree._Element:
        """fields: (name, 'Ascending'|'Descending') tuples or plain names."""
        c = E("Configuration")
        si = SUB(c, "SortInfo", locale="1033")
        for f in fields:
            name, order = (f, "Ascending") if isinstance(f, str) else f
            if order not in ("Ascending", "Descending"):
                raise BuildError(f"Sort order must be Ascending or Descending, got '{order}'.")
            SUB(si, "Field", field=name, order=order)
        return c

    @staticmethod
    def unique(fields: list[str]) -> etree._Element:
        c = E("Configuration")
        u = SUB(c, "UniqueFields")
        for f in fields:
            SUB(u, "Field", field=f)
        return c

    @staticmethod
    def sample(n: int, mode: str = "First", group_by=()) -> etree._Element:
        c = E("Configuration")
        _text(c, "Mode", _check(mode, "sample_mode"))
        _text(c, "N", n)
        g = SUB(c, "GroupFields", orderChanged="False")
        for f in group_by:
            SUB(g, "Field", name=f)
        return c

    @staticmethod
    def record_id(field: str = "record_id", start: int = 1) -> etree._Element:
        c = E("Configuration")
        for tag, v in [("FieldName", field), ("StartValue", start), ("FieldType", "Int64"), ("FieldSize", 8), ("Position", 0)]:
            _text(c, tag, v)
        return c

    # ------------------------------------------------------------------ join
    @staticmethod
    def join(left_keys: list[str], right_keys: list[str], drop_right_keys: bool = True) -> etree._Element:
        if len(left_keys) != len(right_keys) or not left_keys:
            raise BuildError("Join needs the same non-zero number of left and right key fields.")
        c = E("Configuration", joinByRecordPos="False")
        for side, keys in (("Left", left_keys), ("Right", right_keys)):
            ji = SUB(c, "JoinInfo", connection=side)
            for k in keys:
                SUB(ji, "Field", field=k)
        sc = SUB(SUB(c, "SelectConfiguration"), "Configuration", outputConnection="Join")
        _val(sc, "OrderChanged", False)
        _val(sc, "CommaDecimal", False)
        sf = SUB(sc, "SelectFields")
        if drop_right_keys:
            for k in right_keys:
                SUB(sf, "SelectField", field=f"Right_{k}", selected="False", rename=f"Right_{k}", input="Right_")
        SUB(sf, "SelectField", field="*Unknown", selected="True")
        return c

    @staticmethod
    def union(error_mode: str = "Error", set_output_order: bool = True) -> etree._Element:
        """By-name union. OutputOrder is filled from the connected inputs when the workflow is saved."""
        c = E("Configuration")
        _text(c, "ByName_ErrorMode", _check(error_mode, "union_error_mode"))
        _text(c, "ByName_OutputMode", "All")
        _text(c, "Mode", "ByName")
        _val(c, "SetOutputOrder", set_output_order)
        return c

    @staticmethod
    def append_fields(cartesian: str = "Error") -> etree._Element:
        c = E("Configuration")
        _text(c, "CartesianMode", _check(cartesian, "cartesian"))
        sc = SUB(SUB(c, "SelectConfiguration"), "Configuration", outputConnection="Output")
        _val(sc, "OrderChanged", False)
        _val(sc, "CommaDecimal", False)
        SUB(SUB(sc, "SelectFields"), "SelectField", field="*Unknown", selected="True")
        return c

    # ------------------------------------------------------------- transform
    @staticmethod
    def summarize(fields, _family: str = "summarize_action") -> etree._Element:
        """fields: (field, action, rename) tuples."""
        c = E("Configuration")
        sf = SUB(c, "SummarizeFields")
        for field, action, rename in fields:
            SUB(sf, "SummarizeField", field=field, action=_check(action, _family), rename=rename)
        return c

    @staticmethod
    def cross_tab(group_fields: list[str], header_field: str, data_field: str, method: str = "Sum") -> etree._Element:
        c = E("Configuration")
        g = SUB(c, "GroupFields")
        for f in group_fields:
            SUB(g, "Field", field=f)
        SUB(c, "HeaderField", field=header_field)
        SUB(c, "DataField", field=data_field)
        SUB(SUB(c, "Methods"), "Method", method=_check(method, "cross_tab_method"))
        return c

    @staticmethod
    def transpose(key_fields: list[str], data_fields: list[str]) -> etree._Element:
        c = E("Configuration")
        _text(c, "ErrorWarn", "Warn")
        k = SUB(c, "KeyFields")
        for f in key_fields:
            SUB(k, "Field", field=f)
        d = SUB(c, "DataFields")
        for f in data_fields:
            SUB(d, "Field", field=f, selected="True")
        SUB(d, "Field", field="*Unknown", selected="False")
        return c

    # -------------------------------------------------------------- controls
    @staticmethod
    def test(tests) -> etree._Element:
        """tests: (name, input_number, type, value) tuples. input_number is 1-based, in the order inputs are connected."""
        c = E("Configuration")
        ts = SUB(c, "Tests")
        for name, input_number, typ, value in tests:
            t = SUB(ts, "Test")
            _text(t, "Name", name)
            _text(t, "Connection", f"#{int(input_number)}")
            _text(t, "Type", _check(typ, "test_type"))
            _text(t, "Value", value)
        _val(c, "DontReportSubsequent", True)
        return c

    @staticmethod
    def message(expression: str, when: str = "Filter", condition: str | None = None, typ: str = "Error", priority: str = "High") -> etree._Element:
        """expression is an Alteryx expression that yields the text, e.g. '"Break in " + [segment]'."""
        c = E("Configuration")
        _text(c, "When", _check(when, "message_when"))
        if when == "Filter":
            if not condition:
                raise BuildError("Message with when='Filter' needs a condition expression.")
            _text(c, "Filter", condition)
        _text(c, "Type", _check(typ, "message_type"))
        _text(c, "Priority", _check(priority, "message_priority"))
        _text(c, "Transient", "False")
        _text(c, "MessageExpression", expression)
        return c

    @staticmethod
    def expect_equal() -> etree._Element:
        return E("Configuration")

    # ------------------------------------------------------------- interface
    @staticmethod
    def macro_input(anchor_name: str, fields: list[str], rows: list[list]) -> etree._Element:
        c = E("Configuration")
        _val(c, "UseFileInput", False)
        _text(c, "Name", anchor_name)
        _text(c, "Abbrev")
        _val(c, "ShowFieldMap", False)
        _val(c, "Optional", False)
        SUB(c, "TextInput").append(cfg.text_input(fields, rows))
        return c

    @staticmethod
    def macro_output(anchor_name: str) -> etree._Element:
        c = E("Configuration")
        _text(c, "Name", anchor_name)
        _text(c, "Abbrev")
        return c

    # ------------------------------------------------------------------ in-db
    @staticmethod
    def connect_indb(connection_name: str, sql: str) -> etree._Element:
        if SECRET_RX.search(connection_name) or "=" in connection_name or ";" in connection_name:
            raise BuildError("Connect In-DB takes the NAME of a saved In-DB connection (backed by DCM), never a connection string.")
        c = E("Configuration")
        _text(c, "Connection", connection_name)
        _text(c, "Query", sql)
        return c

    @staticmethod
    def formula_indb(fields) -> etree._Element:
        """fields: (field, type, sql_expression) tuples. Expressions are database SQL."""
        c = E("Configuration")
        _val(c, "ValidateBeforeRun", True)
        ff = SUB(c, "FormulaFields")
        for field, typ, expression in fields:
            SUB(ff, "FormulaField", field=field, type=typ, expression=expression)
        return c

    @staticmethod
    def join_indb(left_keys: list[str], right_keys: list[str], mode: str = "INNER") -> etree._Element:
        c = E("Configuration")
        _text(c, "JoinMode", _check(mode, "join_indb_mode"))
        jf = SUB(c, "JoinFields")
        for side, keys in (("Left", left_keys), ("Right", right_keys)):
            ji = SUB(jf, "JoinInfo", connection=side)
            for k in keys:
                SUB(ji, "Field", field=k)
        return c

    @staticmethod
    def summarize_indb(fields) -> etree._Element:
        return cfg.summarize(fields, _family="summarize_indb_action")

    @staticmethod
    def select_indb(fields, unknown: bool = False) -> etree._Element:
        for f in fields:
            if not isinstance(f, str) and len(f) > 1 and (f[1] or (len(f) > 2 and f[2])):
                raise BuildError("Select In-DB cannot change type or size; cast in SQL or Formula In-DB.")
        return cfg.select(fields, unknown)

    @staticmethod
    def union_indb() -> etree._Element:
        c = E("Configuration")
        _text(c, "Mode", "ByName")
        _text(c, "FieldMode", "All")
        return c

    @staticmethod
    def stream_out() -> etree._Element:
        c = E("Configuration")
        _val(c, "Sort", False)
        return c

    @staticmethod
    def stream_in(connection_name: str, mode: str = "TempTable") -> etree._Element:
        if SECRET_RX.search(connection_name) or "=" in connection_name:
            raise BuildError("Data Stream In takes the NAME of a saved In-DB connection, never a connection string.")
        c = E("Configuration")
        _text(c, "Connection", connection_name)
        _text(c, "CreateMode", _check(mode, "stream_in_mode"))
        SUB(c, "Table")
        return c

    @staticmethod
    def write_indb(table: str, mode: str = "Overwrite", force: bool = False) -> etree._Element:
        c = E("Configuration")
        SUB(c, "FormatSpecificOptions")
        _text(c, "Table", table)
        _text(c, "CreateMode", _check(mode, "write_indb_mode", force))
        return c


class Node:
    def __init__(self, wf: "Workflow", tool_id: int, key: str | None, config, note: str, container: "Container | None"):
        self.wf, self.tool_id, self.key, self.config, self.note, self.container = wf, tool_id, key, config, note, container
        self.spec = ayx_catalog.tool(key) if key else None
        self.macro: str | None = None
        self.macro_inputs: list[str] = []
        self.macro_outputs: list[str] = []
        self.annotation_name = ""
        self.x = self.y = 0
        self.width = self.height = None

    @property
    def inputs(self) -> list[str]:
        return self.macro_inputs if self.macro else self.spec["inputs"]

    @property
    def outputs(self) -> list[str]:
        return self.macro_outputs if self.macro else self.spec["outputs"]

    def __repr__(self) -> str:
        return f"<Node {self.tool_id} {self.key or self.macro}>"


class Container:
    def __init__(self, wf: "Workflow", tool_id: int, caption: str, style: str, control: bool = False):
        if style not in CONTAINER_STYLES:
            raise BuildError(f"Unknown container style '{style}' (use one of {sorted(CONTAINER_STYLES)}).")
        self.wf, self.tool_id, self.caption, self.style, self.control = wf, tool_id, caption, style, control
        self.children: list[Node] = []

    def add(self, key: str, config=None, note: str = "") -> Node:
        return self.wf.add(key, config, note=note, container=self)

    def add_macro(self, *a, **kw) -> Node:
        return self.wf.add_macro(*a, container=self, **kw)


class Workflow:
    COL, ROW, LEFT, TOP = 156, 120, 99, 54          # one grid for the whole canvas
    PAD_X, PAD_TOP, PAD_BOTTOM, LANE_GAP = 45, 49, 64, 36
    SPARE_ROWS = 2

    def __init__(self, name: str, kind: str = "workflow", description: str = "", author: str = "", company: str = "",
                 profile: str = "production", amp: bool = True, target_ver: str | None = None):
        if kind not in ("workflow", "macro", "app"):
            raise BuildError("kind must be workflow, macro or app.")
        if profile not in ("production", "development"):
            raise BuildError("profile must be production or development.")
        self.name, self.kind, self.description, self.author, self.company = name, kind, description, author, company
        self.profile, self.amp = profile, amp
        self.target_ver = target_ver or ayx_catalog.load_profile()["target_yxmd_ver"]
        self._next_id = 1
        self.nodes: list[Node] = []
        self.containers: list[Container] = []
        self.connections: list[dict] = []
        self.user_constants: list[tuple[str, str, bool]] = []
        self.questions: list[dict] = []
        self.actions: list[dict] = []
        self._header: Node | None = None
        self._tab: Node | None = None
        if kind in ("macro", "app"):
            self._tab = self._new_node("tab", None, "", None)

    # ------------------------------------------------------------ assembling
    def _new_id(self) -> int:
        i = self._next_id
        self._next_id += 1
        return i

    def _new_node(self, key, config, note, container) -> Node:
        n = Node(self, self._new_id(), key, config, note, container)
        self.nodes.append(n)
        if container is not None:
            container.children.append(n)
        return n

    def add(self, key: str, config=None, note: str = "", container: Container | None = None) -> Node:
        spec = ayx_catalog.tool(key)
        if spec["status"] == "unverified" or not spec["plugin"]:
            raise BuildError(f"'{key}' is UNVERIFIED in the catalog ({spec['notes']}). Request a golden template.")
        if spec["restricted"] == "prohibited":
            raise BuildError(f"{spec['name']} is prohibited by policy and is never generated.")
        if spec["restricted"] == "approval":
            raise BuildError(f"{spec['name']} needs written approval; build it by hand after approval, the skill will not generate it.")
        if spec["restricted"] == "no-prod" and self.profile == "production":
            raise BuildError(f"{spec['name']} is not allowed in the production profile.")
        if config is None:
            if spec["config_template"] and spec["config_template"] != "<Configuration/>":
                raise BuildError(f"'{key}' needs a configuration; use the matching cfg.* builder.")
            config = E("Configuration")
        if config.tag != "Configuration":
            raise BuildError("config must be a <Configuration> element.")
        if key not in ("comment",) and not note and not spec["gui_only"]:
            raise BuildError(f"Every tool needs an annotation: pass note= for {spec['name']}.")
        if spec["amp_only"] and not self.amp:
            raise BuildError(f"{spec['name']} is AMP only; this workflow has amp=False.")
        if container is not None and container.control and (key.endswith("_indb") or key in ("stream_in", "stream_out")):
            raise BuildError("In-DB connections cannot cross a Control Container boundary; keep In-DB tools outside it.")
        return self._new_node(key, config, note, container)

    def add_macro(self, path: str, inputs: list[str], outputs: list[str], note: str, values: dict | None = None,
                  container: Container | None = None) -> Node:
        """Add a call to a .yxmc. inputs/outputs are the macro's Macro Input / Macro Output <Name> values (plus 'Control' for batch macros)."""
        path = _safe_relative_path(path)
        if not path.lower().endswith(".yxmc"):
            raise BuildError("Macro path must end in .yxmc.")
        c = E("Configuration")
        for k, v in (values or {}).items():
            el = SUB(c, "Value", name=k)
            el.text = etree.CDATA(v) if "\n" in v else v
        n = self._new_node(None, c, note, container)
        n.macro, n.macro_inputs, n.macro_outputs = path.replace("/", "\\"), list(inputs), list(outputs)
        return n

    def container(self, caption: str, style: str = "default", control: bool = False) -> Container:
        if control and not self.amp:
            raise BuildError("Control Container is AMP only.")
        c = Container(self, self._new_id(), caption, style, control)
        self.containers.append(c)
        return c

    def header(self, purpose: str, owner: str, inputs: str, outputs: str, schedule: str, controls: str, euc_id: str,
               change_log: list[str]) -> Node:
        """Mandatory header Comment block (see references/bank-standards.md)."""
        if self._header is not None:
            raise BuildError("The header Comment is already set.")
        text = "\n".join([
            f"WORKFLOW: {self.name}", f"PURPOSE: {purpose}", f"OWNER: {owner}", f"INPUTS: {inputs}", f"OUTPUTS: {outputs}",
            f"SCHEDULE: {schedule}", f"CONTROLS: {controls}", f"EUC/MRM ID: {euc_id}", "CHANGE LOG:",
        ] + [f"  {line}" for line in change_log])
        c = E("Configuration")
        _text(c, "Text", text)
        SUB(c, "Font", name="Arial", size="8.25", style="0")
        SUB(c, "TextColor", name="Black")
        SUB(c, "FillColor", name="White")
        SUB(c, "Shape", shape="0")
        SUB(c, "Justification", Justification="0")
        self._header = self._new_node("comment", c, "", None)
        self._header._lines = text.count("\n") + 1
        return self._header

    def constant(self, name: str, value: str, numeric: bool = False) -> None:
        """User constant, referenced as %User.name% in paths and [User.name] in expressions."""
        if SECRET_RX.search(value):
            raise BuildError("Constants must not hold credentials or connection strings.")
        self.user_constants.append((name, value, numeric))

    def connect(self, origin: Node, dest: Node, origin_anchor: str | None = None, dest_anchor: str | None = None) -> None:
        def pick(node: Node, anchor, choices, side):
            if anchor is None:
                if len(choices) != 1:
                    raise BuildError(f"{node} has {side} anchors {choices}; name one explicitly.")
                return choices[0]
            if anchor not in choices:
                raise BuildError(f"'{anchor}' is not a verified {side} anchor of {node} (verified: {choices}).")
            return anchor
        if origin.wf is not self or dest.wf is not self:
            raise BuildError("Both tools must belong to this workflow.")
        oa = pick(origin, origin_anchor, origin.outputs, "output")
        da = pick(dest, dest_anchor, dest.inputs, "input")
        if any(c["o"] is origin and c["oa"] == oa and c["d"] is dest and c["da"] == da for c in self.connections):
            raise BuildError(f"Duplicate connection {origin}:{oa} -> {dest}:{da}.")
        name = None
        if dest.spec and dest.spec["named_inputs"]:
            name = f"#{1 + sum(1 for c in self.connections if c['d'] is dest)}"
        self.connections.append({"o": origin, "oa": oa, "d": dest, "da": da, "name": name})

    # ---------------------------------------------------- interface (macro/app)
    def question(self, kind: str, name: str | None, description: str, default: str = "", values: list[str] | None = None) -> Node:
        """Add an interface question. kind: control_param | date | drop_down | text_box.

        Reference the answer as %Question.<name>% (text substitution) inside expressions and paths,
        or drive a tool setting with action()."""
        if self.kind == "workflow":
            raise BuildError("Interface tools belong in a macro or an analytic app.")
        if kind not in ("control_param", "date", "drop_down", "text_box"):
            raise BuildError(f"Question kind '{kind}' has no verified template.")
        if kind == "control_param" and self.kind != "macro":
            raise BuildError("Control Parameter is for batch macros.")
        n = self._new_node(kind, E("Configuration"), "", None)
        if name is None:  # Designer's default label
            name = f"{ayx_catalog.tool(kind)['name']} ({n.tool_id})"
        n.annotation_name = name
        q = {"node": n, "kind": kind, "name": name, "description": description, "default": default, "values": values or []}
        if kind == "drop_down" and not q["values"]:
            raise BuildError("Drop Down needs manual values.")
        self.questions.append(q)
        return n

    def action(self, question: Node, target: Node, destination: str, replace_text: str, note: str = "Update value") -> Node:
        """Action (Update Value, replace a specific string). destination is the path under the target's
        Configuration, e.g. 'Expression' for a Filter. replace_text must occur in that value."""
        if not any(q["node"] is question for q in self.questions):
            raise BuildError("action() needs a node created by question().")
        target_el = target.config.find(destination.split("/@")[0]) if destination else None
        target_value = None
        if target_el is not None:
            target_value = target_el.get(destination.split("/@")[1]) if "/@" in destination else target_el.text
        if target_value is None or replace_text not in target_value:
            raise BuildError(f"'{replace_text}' was not found at {destination} in {target}; the action would do nothing.")
        a = self._new_node("action", E("Configuration"), note, None)
        self.connections.append({"o": question, "oa": "Question", "d": a, "da": "Question", "name": "#1"})
        self.connections.append({"o": a, "oa": "Action", "d": target, "da": "Action", "name": "#2"})
        self.actions.append({"node": a, "target": target, "destination": destination, "replace_text": replace_text})
        return a

    # ----------------------------------------------------------------- layout
    def _layout(self) -> None:
        """Place every tool so the canvas reads left to right with as few crossings as possible.

        - Column = how far the tool is from its sources, so every connector points right.
        - Stage containers run left to right in the order they were created; a 'control' container
          sits in its own lane underneath, so control taps drop down instead of cutting across the main flow.
        - Row = chosen per column to keep connectors straight and stop them crossing or running through tools.
        """
        special = {id(n) for n in (self._header, self._tab) if n is not None}
        special |= {id(q["node"]) for q in self.questions} | {id(a["node"]) for a in self.actions}
        engine = [n for n in self.nodes if id(n) not in special]
        eset = {id(n) for n in engine}
        data = [c for c in self.connections if id(c["o"]) in eset and id(c["d"]) in eset]
        preds: dict[int, list[Node]] = {id(n): [] for n in engine}
        succs: dict[int, list[Node]] = {id(n): [] for n in engine}
        for c in data:
            preds[id(c["d"])].append(c["o"])
            succs[id(c["o"])].append(c["d"])

        groups: list[tuple[Container | None, list[Node]]] = [(c, list(c.children)) for c in self.containers]
        loose = [n for n in engine if n.container is None]
        if loose:
            groups.append((None, loose))
        gidx = {id(n): gi for gi, (_, members) in enumerate(groups) for n in members}
        for cont, members in groups:
            if not members:
                raise BuildError(f"Container '{cont.caption}' is empty.")
        for c in data:
            if gidx[id(c["d"])] < gidx[id(c["o"])]:
                a, b = groups[gidx[id(c["o"])]][0], groups[gidx[id(c["d"])]][0]
                raise BuildError(
                    f"{c['o']} in '{a.caption if a else 'no container'}' feeds {c['d']} in '{b.caption if b else 'no container'}', an earlier stage. "
                    "That draws a backward line. Create containers in flow order and keep each tool in the stage where its inputs are ready.")
        lane = [1 if (cont is not None and cont.style == "control") else 0 for cont, _ in groups]

        # ---- columns
        layer: dict[int, int] = {}
        nxt = {0: 0, 1: 0}
        for gi, (cont, members) in enumerate(groups):
            visiting: set[int] = set()

            def lay_of(n: Node) -> int:
                if id(n) in layer:
                    return layer[id(n)]
                if id(n) in visiting:
                    raise BuildError("Connections form a loop.")
                visiting.add(id(n))
                v = nxt[lane[gi]]
                for pnode in preds[id(n)]:
                    v = max(v, lay_of(pnode) + 1)
                visiting.discard(id(n))
                layer[id(n)] = v
                return v

            for n in members:
                lay_of(n)
            if cont is not None and cont.style == "output":       # line the outputs up in one column
                last = max(layer[id(n)] for n in members)
                for n in members:
                    if not any(gidx[id(x)] == gi for x in succs[id(n)]):
                        layer[id(n)] = last
            nxt[lane[gi]] = max(layer[id(n)] for n in members) + 1

        # ---- vertical frame
        y0 = self.TOP
        if self._header is not None:
            self._header.x, self._header.y = 54, 54
            self._header.width, self._header.height = 720, 24 + 14 * self._header._lines
            y0 = 54 + self._header.height + 60
        if self.questions:
            for i, q in enumerate(self.questions):
                q["node"].x, q["node"].y, q["node"].width, q["node"].height = self.LEFT + i * self.COL, y0, 59, 59
            for a in self.actions:
                src = next(c["o"] for c in self.connections if c["d"] is a["node"])
                a["node"].x, a["node"].y, a["node"].width, a["node"].height = src.x, y0 + 96, 59, 59
            y0 += 96 + 59 + 84
        if self._tab is not None:
            self._tab.x = self._tab.y = 0
            self._tab.width = self._tab.height = 59

        per_col: list[dict[int, list[Node]]] = []
        rows_in: list[int] = []
        for gi, (_, members) in enumerate(groups):
            cols: dict[int, list[Node]] = {}
            for n in members:
                cols.setdefault(layer[id(n)], []).append(n)
            per_col.append(cols)
            rows_in.append(max(len(v) for v in cols.values()) + self.SPARE_ROWS)    # spare rows let a line step around a tool
        height = lambda gi, rows: self.PAD_TOP + (rows - 1) * self.ROW + ayx_layout.TOOL + self.PAD_BOTTOM
        lane_top = {0: y0, 1: y0 + max([height(gi, rows_in[gi]) for gi in range(len(groups)) if lane[gi] == 0] or [0]) + self.LANE_GAP}
        if not any(l == 0 for l in lane):
            lane_top[1] = y0

        def box(n: Node, row: int) -> ayx_layout.Box:
            return ayx_layout.Box(str(n.tool_id), self.LEFT + layer[id(n)] * self.COL,
                                  lane_top[lane[gidx[id(n)]]] + self.PAD_TOP + row * self.ROW, key=n.key)

        edges = [ayx_layout.Edge(str(c["o"].tool_id), c["oa"], str(c["d"].tool_id), c["da"]) for c in data]
        placed: dict[str, ayx_layout.Box] = {}
        row_of: dict[int, int] = {}

        def cost(members: list[Node], perm: tuple, others: dict, fixed: list) -> float:
            boxes = dict(others)
            for n, r in zip(members, perm):
                boxes[str(n.tool_id)] = box(n, r)
            mine = {str(n.tool_id) for n in members}
            inv = [(e, ayx_layout.path(e, boxes)) for e in edges if (e.o in mine or e.d in mine) and e.o in boxes and e.d in boxes]
            total = 0.0
            for i, (e1, p1) in enumerate(inv):
                total += abs(p1[-1][1] - p1[0][1])                                   # straight lines are cheapest
                for e2, p2 in fixed:
                    if not ayx_layout.same_anchor(e1, e2) and ayx_layout.paths_cross(p1, p2):
                        total += 1000
                for e2, p2 in inv[i + 1:]:
                    if not ayx_layout.same_anchor(e1, e2) and ayx_layout.paths_cross(p1, p2):
                        total += 1000
                total += 3000 * sum(1 for b in boxes.values() if b.id not in (e1.o, e1.d) and ayx_layout.path_hits_box(p1, b))
            for e2, p2 in fixed:
                total += 3000 * sum(1 for k in mine if k not in (e2.o, e2.d) and ayx_layout.path_hits_box(p2, boxes[k]))
            return total + 0.01 * sum(perm)

        def place(gi: int, col: int) -> bool:
            members = per_col[gi][col]
            mine = {str(n.tool_id) for n in members}
            others = {k: b for k, b in placed.items() if k not in mine}
            fixed = [(e, ayx_layout.path(e, others)) for e in edges if e.o in others and e.d in others]
            slots = range(rows_in[gi])
            n_perm = 1
            for i in range(len(members)):
                n_perm *= len(slots) - i
            if n_perm <= 5040:
                candidates = permutations(slots, len(members))
            else:                                                                    # too many to try: keep creation order
                candidates = [tuple(range(len(members)))]
            best = min(candidates, key=lambda perm: cost(members, perm, others, fixed))
            changed = False
            for n, r in zip(members, best):
                changed |= row_of.get(id(n)) != r
                row_of[id(n)] = r
                placed[str(n.tool_id)] = box(n, r)
            return changed

        units = sorted({(layer[id(n)], gidx[id(n)]) for n in engine})
        for col, gi in units:                       # first pass: each column sees only what is already to its left
            place(gi, col)
        for sweep in range(4):                      # refine: every column sees the whole canvas
            order = units if sweep % 2 == 0 else list(reversed(units))
            if not any([place(gi, col) for col, gi in order]):
                break

        # ---- whole-canvas refinement: straighten the main line of each stage and untangle what is left
        prim: dict[int, int] = {}
        for i, c in enumerate(data):                   # a tool's main input: its first data anchor, never a batch Control feed
            order = ayx_layout.INPUT_ORDER.get(c["d"].key or "")
            cur = prim.get(id(c["d"]))
            if cur is None or (order and c["da"] == order[0]) or (data[cur]["da"] == "Control" and c["da"] != "Control"):
                prim[id(c["d"])] = i
        weight = []
        for i, c in enumerate(data):
            if lane[gidx[id(c["o"])]] != lane[gidx[id(c["d"])]]:
                weight.append(0.3)                      # a drop between lanes is diagonal whatever the row
            else:
                weight.append(3.0 if prim[id(c["d"])] == i else 1.0)   # keep each tool level with its main input

        def total(rows: dict[int, int]) -> float:
            boxes = {str(n.tool_id): box(n, rows[id(n)]) for n in engine}
            paths = [ayx_layout.path(e, boxes) for e in edges]
            blist = list(boxes.values())
            t = 2.0 * sum(rows.values())
            for i, (e1, p1) in enumerate(zip(edges, paths)):
                t += weight[i] * abs(p1[-1][1] - p1[0][1])
                for j in range(i + 1, len(edges)):
                    if not ayx_layout.same_anchor(e1, edges[j]) and ayx_layout.paths_cross(p1, paths[j]):
                        t += 1000
                t += 3000 * sum(1 for b in blist if b.id not in (e1.o, e1.d) and ayx_layout.path_hits_box(p1, b))
                t += 150 * sum(1 for b in blist if b.id not in (e1.o, e1.d) and ayx_layout.path_hits_box(p1, ayx_layout.label_zone(b)))
            return t

        def moves():
            for n in engine:                            # move a tool to another row of its column, swapping if occupied
                gi, col = gidx[id(n)], layer[id(n)]
                for r in range(rows_in[gi]):
                    if r != row_of[id(n)]:
                        other = next((m for m in per_col[gi][col] if m is not n and row_of[id(m)] == r), None)
                        yield {id(n): r, **({id(other): row_of[id(n)]} if other is not None else {})}
            for gi, (_, members) in enumerate(groups):
                for r1 in range(rows_in[gi]):           # swap two whole rows of a stage
                    for r2 in range(r1 + 1, rows_in[gi]):
                        change = {id(n): (r2 if row_of[id(n)] == r1 else r1) for n in members if row_of[id(n)] in (r1, r2)}
                        if change:
                            yield change
                for col in sorted(per_col[gi])[1:]:     # swap two rows from one column rightwards (untwists a branch)
                    for r1 in range(rows_in[gi]):
                        for r2 in range(r1 + 1, rows_in[gi]):
                            change = {id(n): (r2 if row_of[id(n)] == r1 else r1) for n in members
                                      if layer[id(n)] >= col and row_of[id(n)] in (r1, r2)}
                            if change:
                                yield change
                for delta in (-1, 1):                   # slide a whole stage up or down to line up with its neighbours
                    if all(0 <= row_of[id(n)] + delta < rows_in[gi] for n in members):
                        yield {id(n): row_of[id(n)] + delta for n in members}

        def lane_moves():
            """Swap two rows across every stage of a lane, up to a column: reorders parallel branches end to end."""
            for ln in (0, 1):
                mine = [n for n in engine if lane[gidx[id(n)]] == ln]
                if not mine:
                    continue
                depth = min(rows_in[gi] for gi in range(len(groups)) if lane[gi] == ln)
                for col in sorted({layer[id(n)] for n in mine}):
                    for r1 in range(depth):
                        for r2 in range(r1 + 1, depth):
                            change = {id(n): (r2 if row_of[id(n)] == r1 else r1) for n in mine
                                      if layer[id(n)] <= col and row_of[id(n)] in (r1, r2)}
                            if change:
                                yield change

        def refine() -> None:
            best = total(row_of)
            for _ in range(40):
                improved = False
                for source in (moves, lane_moves):
                    for change in source():
                        trial = dict(row_of)
                        trial.update(change)
                        c = total(trial)
                        if c < best - 1e-6:
                            row_of.update(change)
                            best, improved = c, True
                if not improved:
                    break

        def hard(rows: dict[int, int]) -> int:
            boxes = {str(n.tool_id): box(n, rows[id(n)]) for n in engine}
            return len(ayx_layout.crossings(edges, boxes)) + len(ayx_layout.through_tools(edges, boxes))

        refine()
        # close up unused rows, per lane so rows stay aligned across that lane's containers,
        # but only where closing the gap does not push a line through a tool or create a crossing
        for ln in (0, 1):
            mine = [n for n in engine if lane[gidx[id(n)]] == ln]
            used = sorted({row_of[id(n)] for n in mine})
            remap = {r: i for i, r in enumerate(used)}
            trial = dict(row_of)
            trial.update({id(n): remap[row_of[id(n)]] for n in mine})
            if hard(trial) <= hard(row_of):
                row_of.update(trial)
        rows_used = lambda gi: max(row_of[id(n)] for n in groups[gi][1]) + 1
        if any(l == 0 for l in lane):               # pull the control lane up under the main lane, then settle once more
            top0 = max(rows_used(gi) for gi in range(len(groups)) if lane[gi] == 0)
            for gi in range(len(groups)):
                if lane[gi] == 0:
                    rows_in[gi] = top0
            lane_top[1] = y0 + height(0, top0) + self.LANE_GAP
            refine()
        for n in engine:
            b = box(n, row_of[id(n)])
            n.x, n.y = int(b.x), int(b.y)
        for gi, (cont, members) in enumerate(groups):
            if cont is None:
                continue
            xs = [n.x for n in members]
            cont.x, cont.y = min(xs) - self.PAD_X, lane_top[lane[gi]]
            cont.width = max(xs) - min(xs) + ayx_layout.TOOL + 2 * self.PAD_X
            cont.height = height(gi, rows_used(gi))

    def layout_report(self) -> dict:
        """Readability metrics for the laid-out canvas: crossings, backward lines, overlaps, lines through tools."""
        self._layout()
        special = {id(n) for n in (self._header, self._tab) if n is not None}
        boxes = {str(n.tool_id): ayx_layout.Box(str(n.tool_id), n.x, n.y, n.width or ayx_layout.TOOL, n.width or ayx_layout.TOOL, n.key)
                 for n in self.nodes if id(n) not in special}
        edges = [ayx_layout.Edge(str(c["o"].tool_id), c["oa"], str(c["d"].tool_id), c["da"]) for c in self.connections]
        m = ayx_layout.metrics(edges, boxes)
        m["budget"] = ayx_layout.crossing_budget(m["connections"], ayx_catalog.load_profile())
        return m

    # ------------------------------------------------------------- serialising
    def _node_xml(self, n: Node) -> etree._Element:
        el = E("Node", ToolID=str(n.tool_id))
        gs = SUB(el, "GuiSettings") if n.macro else SUB(el, "GuiSettings", Plugin=n.spec["plugin"])
        pos = SUB(gs, "Position", x=str(n.x), y=str(n.y))
        if n.width is not None:
            pos.set("width", str(n.width))
            pos.set("height", str(n.height))
        props = SUB(el, "Properties")
        if n is not self._tab:
            props.append(n.config)
        ann = SUB(props, "Annotation", DisplayMode="0")
        _text(ann, "Name", n.annotation_name)
        if n.note:
            _text(ann, "AnnotationText", n.note)
        _text(ann, "DefaultAnnotationText", n.annotation_name)
        _val(ann, "Left", False)
        if n.macro:
            SUB(el, "EngineSettings", Macro=n.macro)
        elif n.spec["entry_point"]:
            SUB(el, "EngineSettings", EngineDll=n.spec["engine_dll"], EngineDllEntryPoint=n.spec["entry_point"])
        elif not n.spec["gui_only"]:
            raise BuildError(f"{n} has no verified engine entry point.")
        return el

    def _container_xml(self, c: Container) -> etree._Element:
        spec = ayx_catalog.tool("control_container" if c.control else "tool_container")
        el = E("Node", ToolID=str(c.tool_id))
        gs = SUB(el, "GuiSettings", Plugin=spec["plugin"])
        SUB(gs, "Position", x=str(c.x), y=str(c.y), width=str(c.width), height=str(c.height))
        props = SUB(el, "Properties")
        conf = SUB(props, "Configuration")
        _text(conf, "Caption", c.caption)
        SUB(conf, "Style", Transparency="25", Margin="25", **CONTAINER_STYLES[c.style])
        _val(conf, "Disabled", False)
        if c.control:
            _text(conf, "SuppressErrorsDesignTime", "Error")
            _text(conf, "SuppressErrorsRunTime", "Error")
        _val(conf, "Folded", False)
        ann = SUB(props, "Annotation", DisplayMode="0")
        SUB(ann, "Name")
        SUB(ann, "DefaultAnnotationText")
        _val(ann, "Left", False)
        if c.control:
            SUB(el, "EngineSettings", EngineDll=spec["engine_dll"], EngineDllEntryPoint=spec["entry_point"])
        kids = SUB(el, "ChildNodes")
        for n in c.children:
            kids.append(self._node_xml(n))
        return el

    def _runtime_properties(self) -> etree._Element:
        rp = E("RuntimeProperties")
        acts = SUB(rp, "Actions")
        if self.actions:
            nc = SUB(acts, "NoCondition")
            _text(nc, "Type", "NoCondition")
            _text(nc, "Description", "(Always Run)")
            tr = SUB(nc, "True")
            for a in self.actions:
                ae = SUB(tr, "Action")
                _text(ae, "Type", "UpdateValue")
                SUB(ae, "Description")
                _val(ae, "ToolId", a["node"].tool_id)
                _text(ae, "Mode", "Simple")
                SUB(ae, "Variable")
                _val(ae, "Replace", True)
                _text(ae, "ReplaceText", a["replace_text"])
                _text(ae, "Destination", f"{a['target'].tool_id}/{a['destination']}")
        qs = SUB(SUB(rp, "Questions"), "Question")
        _text(qs, "Type", "Tab")
        _text(qs, "Description", "Questions")
        _text(qs, "Name", f"Tab ({self._tab.tool_id})")
        _val(qs, "ToolId", self._tab.tool_id)
        inner = SUB(qs, "Questions")
        for q in self._all_questions():
            qe = SUB(inner, "Question")
            _text(qe, "Type", q["type"])
            _text(qe, "Description", q["description"])
            _text(qe, "Name", q["name"])
            _val(qe, "ToolId", q["tool_id"])
            if q["type"] == "ListBox":
                _val(qe, "Multiple", False)
                SUB(qe, "Default")  # design-time default lives in the Question constant; this element's semantics are unverified
                _text(qe, "Mode", "Manual")
                mv = SUB(qe, "Manual_Values")
                mv.text = etree.CDATA("".join(v + "\n" for v in q["values"]))
            elif q["type"] == "TextBox":
                _text(qe, "Default", q["default"])
                _val(qe, "Password", False)
                _val(qe, "Multiline", False)
                _val(qe, "Hidden", False)
        _text(rp, "ModuleType", "Macro" if self.kind == "macro" else "Wizard")
        _val(rp, "MacroCustomHelp", False)
        _val(rp, "MacroDynamicOutputFields", False)
        _val(rp, "MacroImageStd", 39 if self.kind == "macro" else 0)
        SUB(rp, "MacroInputs")
        SUB(rp, "MacroOutputs")
        cps = [q for q in self.questions if q["kind"] == "control_param"]
        if cps:
            bm = SUB(rp, "BatchMacro")
            _text(bm, "OutputMode", "AllSame")
            cpe = SUB(bm, "ControlParams")
            for q in cps:
                one = SUB(cpe, "ControlParam")
                _text(one, "Name", q["name"])
                _text(one, "Description", q["description"])
        _val(rp, "Wiz_CustomHelp", False)
        _val(rp, "Wiz_CustomGraphic", False)
        _val(rp, "Wiz_ShowOutput", True)
        wo = SUB(rp, "Wiz_OpenOutputTools")
        for n in self.nodes:
            if n.key in ("output_data", "macro_output") or (self.kind == "macro" and n.key == "macro_input"):
                SUB(wo, "Tool", ToolId=str(n.tool_id), Selected="True")
        SUB(rp, "Wiz_OutputMessage")
        SUB(rp, "Wiz_NoOutputFilesMessage")
        SUB(rp, "Wiz_ChainRunWizard")
        return rp

    def _all_questions(self) -> list[dict]:
        type_of = {"control_param": "ControlParam", "date": "Date", "drop_down": "ListBox", "text_box": "TextBox"}
        out = []
        for n in self.nodes:
            q = next((q for q in self.questions if q["node"] is n), None)
            if q:
                out.append({"type": type_of[q["kind"]], "name": q["name"], "description": q["description"], "tool_id": n.tool_id,
                            "default": q["default"], "values": q["values"], "kind": q["kind"]})
            elif n.key == "macro_input":
                label = f"Macro Input ({n.tool_id})"
                out.append({"type": "MacroInput", "name": label, "description": label, "tool_id": n.tool_id, "kind": "macro_input"})
            elif n.key == "macro_output":
                label = f"Macro Output ({n.tool_id})"
                out.append({"type": "MacroOutput", "name": label, "description": label, "tool_id": n.tool_id, "kind": "macro_output"})
        return out

    def to_xml(self) -> etree._Element:
        if self._header is None:
            raise BuildError("Call header() first: every workflow carries the mandatory header Comment.")
        if self.kind != "workflow" and any(n.key in ("macro_input", "macro_output") for n in self.nodes) and self.kind != "macro":
            raise BuildError("Macro Input/Output tools belong in a macro.")
        for n in self.nodes:
            if n.spec and n.spec["named_inputs"] and n.key in ("union",):
                names = [c["name"] for c in self.connections if c["d"] is n]
                if len(names) < 2:
                    raise BuildError(f"{n} needs at least two inputs.")
                old = n.config.find("OutputOrder")
                if old is not None:
                    n.config.remove(old)
                if n.config.find("SetOutputOrder").get("value") == "True":
                    oo = SUB(n.config, "OutputOrder")
                    for nm in names:
                        _text(oo, "Connection", nm)
            if n.key == "test":
                have = {c["name"] for c in self.connections if c["d"] is n}
                want = {t.findtext("Connection") for t in n.config.iter("Test")}
                if want != have:
                    raise BuildError(f"{n}: tests reference {sorted(want)} but connected inputs are {sorted(have)}. Under AMP every input needs a test.")
            incoming = sum(1 for c in self.connections if c["d"] is n)
            if self.amp and incoming > 32:
                raise BuildError(f"{n} has {incoming} incoming connections; AMP allows 32.")
        self._layout()
        root = E("AlteryxDocument", yxmdVer=self.target_ver)
        if self.amp:
            root.set("RunE2", "T")
        nodes = SUB(root, "Nodes")
        if self._tab is not None:
            nodes.append(self._node_xml(self._tab))
        nodes.append(self._node_xml(self._header))
        for n in self.nodes:
            if n.container is None and n is not self._header and n is not self._tab:
                nodes.append(self._node_xml(n))
        for c in self.containers:
            nodes.append(self._container_xml(c))
        conns = SUB(root, "Connections")
        for c in self.connections:
            ce = SUB(conns, "Connection")
            if c["name"]:
                ce.set("name", c["name"])
            SUB(ce, "Origin", ToolID=str(c["o"].tool_id), Connection=c["oa"])
            SUB(ce, "Destination", ToolID=str(c["d"].tool_id), Connection=c["da"])
        p = SUB(root, "Properties")
        SUB(p, "Memory", default="True")
        _val(p, "GlobalRecordLimit", 0)
        SUB(p, "TempFiles", default="True")
        SUB(p, "Annotation", on="True", includeToolName="False")
        _val(p, "ConvErrorLimit", 10)
        _val(p, "ConvErrorLimit_Stop", self.profile == "production")
        _val(p, "CancelOnError", self.profile == "production")
        _val(p, "DisableBrowse", self.profile == "production")
        _val(p, "EnablePerformanceProfiling", False)
        _val(p, "RunWithE2", self.amp)
        _val(p, "DisableAllOutput", False)
        _val(p, "ShowAllMacroMessages", False)
        _val(p, "ShowConnectionStatusIsOn", True)
        _val(p, "ShowConnectionStatusOnlyWhenRunning", True)
        _val(p, "ZoomLevel", 0)
        _text(p, "LayoutType", "Horizontal")
        consts = [("User", n, v, num) for n, v, num in self.user_constants]
        if self.kind != "workflow":
            for q in self._all_questions():
                consts.append(("Question", ("ControlParam." if q["kind"] == "control_param" else "") + q["name"], q.get("default", "") or "", False))
        if consts:
            ce = SUB(p, "Constants")
            for ns, name, value, numeric in consts:
                one = SUB(ce, "Constant")
                _text(one, "Namespace", ns)
                _text(one, "Name", name)
                _text(one, "Value", value)
                _val(one, "IsNumeric", numeric)
        mi = SUB(p, "MetaInfo")
        _val(mi, "NameIsFileName", True)
        _text(mi, "Name", self.name)
        _text(mi, "Description", self.description)
        for tag in ("RootToolName", "ToolVersion"):
            SUB(mi, tag)
        _val(mi, "ToolInDb", False)
        for tag in ("CategoryName", "SearchTags"):
            SUB(mi, tag)
        _text(mi, "Author", self.author)
        _text(mi, "Company", self.company)
        SUB(mi, "Copyright")
        SUB(mi, "DescriptionLink", actual="", displayed="")
        ex = SUB(mi, "Example")
        SUB(ex, "Description")
        SUB(ex, "File")
        _val(SUB(p, "Events"), "Enabled", True)
        if self.kind != "workflow":
            p.append(self._runtime_properties())
        return root

    def to_string(self) -> str:
        root = self.to_xml()
        etree.indent(root, space="  ")
        return '<?xml version="1.0"?>\n' + etree.tostring(root, encoding="unicode") + "\n"

    def save(self, path: str | Path, allow_tangled: bool = False) -> Path:
        path = Path(path)
        want = {"workflow": ".yxmd", "macro": ".yxmc", "app": ".yxwz"}[self.kind]
        if path.suffix.lower() != want:
            raise BuildError(f"A {self.kind} is saved as {want}, not {path.suffix}.")
        text = self.to_string()
        if not allow_tangled:
            m = self.layout_report()
            problems = []
            if len(m["crossings"]) > m["budget"]:
                problems.append(f"{len(m['crossings'])} connectors cross (limit {m['budget']})")
            if m["through_tools"]:
                problems.append(f"{len(m['through_tools'])} connector(s) run through another tool")
            if m["backward"]:
                problems.append(f"{len(m['backward'])} connector(s) run right to left")
            if m["overlaps"]:
                problems.append(f"{len(m['overlaps'])} tools overlap")
            if problems:
                raise BuildError(
                    "The canvas would be hard to follow: " + "; ".join(problems) + ". Simplify the flow rather than forcing it: "
                    "split a busy stage into two containers or a macro, total each branch next to where it is produced, "
                    "and avoid wiring one tool to many distant ones. See references/bank-standards.md, 'Readable canvas'.")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\r\n")
        return path
