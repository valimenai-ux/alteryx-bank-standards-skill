"""Validate Alteryx .yxmd / .yxmc / .yxwz files: well-formedness, structure, bank policy.

    python ayx_validate.py workflow.yxmd [more files...]
    python ayx_validate.py --profile development draft.yxmd
    python ayx_validate.py --structure-only third_party.yxmd
    python ayx_validate.py --json workflow.yxmd

Exit codes: 0 = no errors, 1 = at least one error (or a warning with --strict), 2 = a file could not be read.

This is a static check. It cannot tell you the workflow runs: that needs the Engine or a
test-open in Designer (see references/validation.md).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

from lxml import etree

import ayx_catalog
import ayx_layout as lay

ERROR, WARNING = "error", "warning"

RX_SECRET = [
    (re.compile(r"(?i)\b(pwd|password|passwd)\s*=\s*[^;\s\"'<]+"), "password in a connection string"),
    (re.compile(r"(?i)\b(secret|token|api[_-]?key|access[_-]?key|private[_-]?key|priv_key_file)\s*[=:]\s*[^;\s\"'<]{4,}"), "secret-like key/value"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key id"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key block"),
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-]{20,}"), "bearer token"),
]
RX_USER_PATH = re.compile(r"(?i)[a-z]:\\(users|documents and settings)\\|/(users|home)/[^/\s]+/")
RX_ABS_PATH = re.compile(r"(?i)(^|[\s\"'=|>])([a-z]:[\\/][^\s<\"']*|\\\\[a-z0-9_.$-]+\\[^\s<\"']+)")
RX_CONN_STRING = re.compile(r"(?i)\b(odbc|oci|oledb|snowbl|bulk)\s*:\s*\S|\bDSN\s*=|\bDriver\s*=\s*\{")
RX_ISO_DATE = re.compile(r"[\"']\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}:\d{2})?[\"']")
RX_SELECT_STAR = re.compile(r"(?is)\bselect\s+\*\s+from\b")
RX_FIELD_REF = re.compile(r"\[([^\[\]]+)\]")
DEFAULT_PERSONAL_FIELDS = r"(?i)(^|_)(ssn|tin|tax_?id|ein|dob|birth|first_?name|last_?name|full_?name|cust(omer)?_?name|acct_?(no|num|number)|account_?(no|num|number)|card_?(no|num|number)|pan|email|phone|mobile|address|addr|zip|postal)(_|$)"
DESIGNER_TEMP_TAGS = {"TempFile", "CurrentTempFile", "TempFileDataProfiling"}
INTERFACE_ANCHORS_IN = {"Action", "Question", "Question Input", "Condition"}
PARSER = etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=False)


def iter_nodes(root):
    """Workflow nodes only: root <Nodes> and nested <ChildNodes>. A <Node> inside a tool's Configuration is data, not a tool."""
    def walk(parent):
        for n in parent.iterfind("Node"):
            yield n
            kids = n.find("ChildNodes")
            if kids is not None:
                yield from walk(kids)
    nodes = root.find("Nodes")
    if nodes is not None:
        yield from walk(nodes)


@dataclass
class Finding:
    rule: str
    severity: str
    tool_id: str | None
    message: str


class Doc:
    """Parsed workflow with the lookups the rules need."""

    def __init__(self, path: Path):
        self.path = path
        self.root = etree.parse(str(path), PARSER).getroot()
        self.nodes = list(iter_nodes(self.root))
        self.by_id: dict[str, list] = {}
        for n in self.nodes:
            self.by_id.setdefault(n.get("ToolID"), []).append(n)
        self.connections = [c for c in self.root.iterfind("Connections/Connection") if c.find("Origin") is not None and c.find("Destination") is not None]
        self.props = self.root.find("Properties")
        self.kind = {".yxmd": "workflow", ".yxmc": "macro", ".yxwz": "app"}.get(path.suffix.lower(), "workflow")

    @staticmethod
    def plugin(n) -> str | None:
        gs = n.find("GuiSettings")
        return gs.get("Plugin") if gs is not None else None

    @staticmethod
    def macro(n) -> str | None:
        es = n.find("EngineSettings")
        return es.get("Macro") if es is not None else None

    @staticmethod
    def config(n):
        return n.find("Properties/Configuration")

    def prop(self, tag: str) -> str | None:
        el = self.props.find(tag) if self.props is not None else None
        if el is None:
            return None
        return el.get("value") if el.get("value") is not None else (el.text or "")

    @property
    def amp(self) -> bool:
        return self.root.get("RunE2") == "T" or self.prop("RunWithE2") == "True"

    def parent_container(self, n):
        p = n.getparent()
        return p.getparent() if p is not None and p.tag == "ChildNodes" else None


def _label(doc: Doc, n) -> str:
    info = ayx_catalog.by_plugin().get(doc.plugin(n) or "")
    return info["name"] if info else (doc.macro(n) or doc.plugin(n) or "tool")


def check_structure(doc: Doc, profile: dict, strict_plugins: bool) -> list[Finding]:
    f: list[Finding] = []
    add = lambda rule, sev, tid, msg: f.append(Finding(rule, sev, tid, msg))
    root = doc.root
    if root.tag != "AlteryxDocument":
        add("S002", ERROR, None, f"Root element is <{root.tag}>, expected <AlteryxDocument>.")
        return f
    ver = ayx_catalog.parse_version(root.get("yxmdVer"))
    target = ayx_catalog.parse_version(profile["target_yxmd_ver"])
    if not ver:
        add("S002", ERROR, None, "Root has no usable yxmdVer attribute.")
    elif ver > target:
        add("S003", ERROR, None, f"yxmdVer {root.get('yxmdVer')} is newer than the target Designer version {profile['target_yxmd_ver']}; older Designer may refuse to open it.")
    for tag in ("Nodes", "Connections", "Properties"):
        if root.find(tag) is None:
            add("S004", ERROR, None, f"Missing <{tag}> under the root.")
    plugins = ayx_catalog.by_plugin()
    allow = set(profile.get("allow_plugins", []))
    for tid, group in doc.by_id.items():
        if tid is None or not tid.isdigit():
            add("S005", ERROR, tid, f"ToolID '{tid}' is not a positive integer.")
        if len(group) > 1:
            add("S005", ERROR, tid, f"ToolID {tid} is used by {len(group)} nodes; IDs are document-wide, including inside containers.")
    for n in doc.nodes:
        tid = n.get("ToolID")
        gs = n.find("GuiSettings")
        if gs is None or gs.find("Position") is None:
            add("S010", ERROR, tid, "Node has no <GuiSettings><Position/>.")
        plugin, macro = doc.plugin(n), doc.macro(n)
        if not plugin and not macro:
            es = n.find("EngineSettings")
            if es is None:
                add("S007", ERROR, tid, "Node has neither a Plugin nor a Macro reference.")
            continue
        if plugin and plugin not in plugins and plugin not in allow:
            add("S007", ERROR if strict_plugins else WARNING, tid,
                f"Plugin '{plugin}' is not in the catalog. If it is real, harvest it from a golden template and add it; if it was typed by hand, it is probably wrong.")
            continue
        info = plugins.get(plugin or "")
        if info and info["curated"]:
            es = n.find("EngineSettings")
            if info["gui_only"]:
                if es is not None and es.get("EngineDllEntryPoint"):
                    add("S011", ERROR, tid, f"{info['name']} is a GUI object and must not have an engine entry point.")
            elif info.get("entry_point"):
                got = es.get("EngineDllEntryPoint") if es is not None else None
                if got != info["entry_point"] and not (es is not None and es.get("EngineDll") in ("Macro",)):
                    add("S011", ERROR, tid, f"{info['name']} must have EngineDllEntryPoint=\"{info['entry_point']}\" in {info['engine_dll']}; found {got!r}.")
            if doc.config(n) is None and info["key"] != "tab":
                add("S010", WARNING, tid, f"{info['name']} has no <Configuration> element.")
            if info["key"] and ayx_catalog.tool(info["key"])["amp_only"] and not doc.amp:
                add("S015", ERROR, tid, f"{info['name']} is AMP only but the workflow is not set to run on AMP.")
    # connections
    incoming: dict[str, list] = {}
    outgoing: dict[str, list] = {}
    for c in doc.connections:
        o, d = c.find("Origin"), c.find("Destination")
        for end, side in ((o, "origin"), (d, "destination")):
            if end.get("ToolID") not in doc.by_id:
                add("S006", ERROR, end.get("ToolID"), f"Connection {side} points to ToolID {end.get('ToolID')}, which does not exist.")
        outgoing.setdefault(o.get("ToolID"), []).append(c)
        incoming.setdefault(d.get("ToolID"), []).append(c)
        for end, side, extra in ((o, "outputs", set()), (d, "inputs", INTERFACE_ANCHORS_IN)):
            group = doc.by_id.get(end.get("ToolID"))
            if not group:
                continue
            n = group[0]
            plugin = doc.plugin(n)
            anchor = end.get("Connection")
            if plugin and plugin in plugins:
                valid = set(plugins[plugin][side]) | extra
                if anchor not in valid:
                    add("S008", ERROR, end.get("ToolID"),
                        f"'{anchor}' is not a known {side[:-1]} anchor of {plugins[plugin]['name']} (known: {sorted(valid - INTERFACE_ANCHORS_IN) or 'none'}).")
            elif doc.macro(n):
                names = _macro_io_names(doc, n)
                if names is None or not names[side]:
                    continue
                valid = names[side] | extra | ({"Control"} if side == "inputs" else set())
                if anchor not in valid:
                    add("S017", ERROR, end.get("ToolID"), f"'{anchor}' is not a Macro {'Input' if side == 'inputs' else 'Output'} name in {doc.macro(n)} (found: {sorted(names[side])}).")
    for n in doc.nodes:
        tid = n.get("ToolID")
        plugin = doc.plugin(n)
        info = plugins.get(plugin or "")
        ins = incoming.get(tid, [])
        if doc.amp and len(ins) > 32:
            add("S013", ERROR, tid, f"{len(ins)} incoming connections; AMP allows at most 32 on one tool.")
        if info and info.get("named_inputs"):
            names = [c.get("name") for c in ins]
            if any(not x for x in names) or len(set(names)) != len(names):
                add("S012", ERROR, tid, f"{info['name']} inputs must each carry a distinct name=\"#n\" on the <Connection>; found {names}.")
            cfg = doc.config(n)
            if cfg is not None:
                refs = [e.text for e in cfg.iterfind("OutputOrder/Connection")] + [e.text for e in cfg.iterfind("Tests/Test/Connection")]
                for r in refs:
                    if r not in names:
                        add("S012", ERROR, tid, f"{info['name']} configuration refers to connection {r!r}, which is not connected.")
                if info["key"] == "test" and doc.amp:
                    tested = {e.text for e in cfg.iterfind("Tests/Test/Connection")}
                    for nm in names:
                        if nm and nm not in tested:
                            add("S012", ERROR, tid, f"Test input {nm} has no test; under AMP that is a run-time error.")
        is_gui = (info and info.get("gui_only")) or (plugin or "").startswith("AlteryxGuiToolkit.")
        if not is_gui and not ins and not outgoing.get(tid) and n.find("ChildNodes") is None:
            add("S009", WARNING, tid, f"{_label(doc, n)} is not connected to anything.")
    if not doc.amp:
        seen: dict[str, str] = {}
        for n in doc.nodes:
            name = (n.findtext("Properties/Annotation/Name") or "").strip()
            if name:
                if name in seen:
                    add("S014", ERROR, n.get("ToolID"), f"Annotation name '{name}' duplicates tool {seen[name]}; the original engine rejects duplicates.")
                seen[name] = n.get("ToolID")
    rp = doc.props.find("RuntimeProperties") if doc.props is not None else None
    if rp is not None:
        for el in rp.iter("ToolId"):
            if el.get("value") not in doc.by_id:
                add("S016", ERROR, el.get("value"), "RuntimeProperties refers to a ToolId that does not exist.")
        for el in rp.iter("Tool"):
            if el.get("ToolId") and el.get("ToolId") not in doc.by_id:
                add("S016", ERROR, el.get("ToolId"), "Wiz_OpenOutputTools refers to a ToolId that does not exist.")
        for el in rp.iter("Destination"):
            head = (el.text or "").split("/")[0]
            if head.isdigit() and head not in doc.by_id:
                add("S016", ERROR, head, f"Action destination '{el.text}' targets a ToolID that does not exist.")
    return f


def _macro_io_names(doc: Doc, n) -> dict | None:
    rel = doc.macro(n).replace("\\", "/")
    p = (doc.path.parent / rel).resolve()
    if not p.exists():
        return None
    try:
        mroot = etree.parse(str(p), PARSER).getroot()
    except etree.XMLSyntaxError:
        return None
    names = {"inputs": set(), "outputs": set()}
    for mn in iter_nodes(mroot):
        plugin = Doc.plugin(mn) or ""
        name = mn.findtext("Properties/Configuration/Name")
        if plugin.endswith("MacroInput.MacroInput") and name:
            names["inputs"].add(name)
        elif plugin.endswith("MacroOutput.MacroOutput") and name:
            names["outputs"].add(name)
    return names


def _text_blobs(n):
    """(element, text) pairs for every text and attribute value in a node's Configuration, skipping Designer temp paths."""
    cfg = Doc.config(n)
    if cfg is None:
        return
    for el in cfg.iter():
        if not isinstance(el.tag, str) or el.tag in DESIGNER_TEMP_TAGS:
            continue
        if el.text and el.text.strip():
            yield el, el.text
        for v in el.attrib.values():
            if v:
                yield el, v


def check_policy(doc: Doc, profile: dict, mode: str) -> list[Finding]:
    f: list[Finding] = []
    prod = mode == "production"
    strict = ERROR if prod else WARNING
    add = lambda rule, sev, tid, msg: f.append(Finding(rule, sev, tid, msg))
    plugins = ayx_catalog.by_plugin()
    allow = set(profile.get("allow_plugins", []))
    key_of = lambda n: (plugins.get(doc.plugin(n) or "") or {}).get("key")
    outgoing: dict[str, list] = {}
    for c in doc.connections:
        outgoing.setdefault(c.find("Origin").get("ToolID"), []).append(c)

    # --- secrets, paths, connections (always errors)
    for n in doc.nodes:
        if n.find("ChildNodes") is not None:
            continue
        tid = n.get("ToolID")
        for pw in n.iterfind("Properties/Configuration//Passwords"):
            if (pw.text or "").strip():
                add("P101", ERROR, tid, "<Passwords> is not empty: the workflow embeds an encrypted password. Use a DCM connection.")
        for el in n.iterfind("Properties/Configuration//*"):
            if isinstance(el.tag, str) and "password" in el.tag.lower() and el.tag != "Passwords" and (el.text or "").strip():
                add("P101", ERROR, tid, f"<{el.tag}> holds a value. Credentials belong in DCM.")
        for el, text in _text_blobs(n):
            for rx, what in RX_SECRET:
                if rx.search(text):
                    add("P102", ERROR, tid, f"Possible {what} in <{el.tag}>. Remove it and use a DCM connection.")
            if RX_USER_PATH.search(text):
                add("P103", ERROR, tid, f"User-specific path in <{el.tag}>. Use a relative path, %Engine.WorkflowDirectory% or a user constant.")
            elif RX_ABS_PATH.search(text) and el.tag in ("File", "Directory", "FileName", "Path", "DW2_Path", "Value", "c"):
                add("P104", ERROR, tid, f"Absolute path in <{el.tag}>. Use a relative path, %Engine.WorkflowDirectory% or a user constant.")
            if el.tag in ("File", "Connection") and RX_CONN_STRING.search(text):
                add("P105", ERROR, tid, f"Raw connection string in <{el.tag}>. Reference a DCM connection or a named In-DB connection instead.")
        key = key_of(n)
        if key == "connect_indb" or key == "stream_in":
            name = (doc.config(n).findtext("Connection") or "").strip() if doc.config(n) is not None else ""
            approved = profile.get("approved_indb_connections") or []
            if approved and name not in approved:
                add("P105", ERROR, tid, f"In-DB connection '{name}' is not in the approved list {approved}.")
    for rp in doc.root.iterfind("Properties/RuntimeProperties"):
        for el in rp.iter():
            if isinstance(el.tag, str) and el.text and RX_USER_PATH.search(el.text):
                add("P103", ERROR, None, f"User-specific path in RuntimeProperties <{el.tag}>.")

    # --- restricted tools
    for n in doc.nodes:
        info = plugins.get(doc.plugin(n) or "")
        if not info or not info.get("curated") or doc.plugin(n) in allow:
            continue
        r = info.get("restricted")
        if r == "prohibited":
            add("P106", ERROR, n.get("ToolID"), f"{info['name']} is prohibited.")
        elif r == "approval":
            add("P107", strict, n.get("ToolID"), f"{info['name']} needs written approval; add its plugin to allow_plugins in site_profile.json once approved.")
        elif r == "no-prod" and prod and doc.prop("DisableBrowse") != "True":
            add("P108", ERROR, n.get("ToolID"), f"{info['name']} in a production build. Remove it or set Disable All Browse Tools.")
        if info.get("status") == "unverified":
            add("P122", ERROR, n.get("ToolID"), f"{info['name']} is UNVERIFIED in the catalog.")

    # --- documentation
    containers = [n for n in doc.nodes if (doc.plugin(n) or "").endswith(("ToolContainer.ToolContainer", "ControlContainer.ControlContainer"))]
    for n in doc.nodes:
        plugin = doc.plugin(n) or ""
        info = plugins.get(plugin)
        gui = plugin.startswith("AlteryxGuiToolkit.") or (info and info.get("gui_only"))
        if gui and not plugin.endswith("Action.Action"):
            continue
        ann = n.find("Properties/Annotation")
        text = "" if ann is None else ((ann.findtext("AnnotationText") or "").strip() or (ann.findtext("Name") or "").strip())
        if not text:
            add("P109", strict, n.get("ToolID"), f"{_label(doc, n)} has no annotation describing its intent.")
        if doc.parent_container(n) is None and not plugin.endswith("Action.Action"):
            add("P112", WARNING, n.get("ToolID"), f"{_label(doc, n)} is outside any Tool Container.")
    header = None
    for n in doc.nodes:
        if (doc.plugin(n) or "") == "AlteryxGuiToolkit.TextBox.TextBox":
            text = (n.findtext("Properties/Configuration/Text") or "").upper()
            if "PURPOSE" in text and "OWNER" in text:
                header = text
                break
    if header is None:
        add("P110", strict, None, "No header Comment block (a Comment tool starting with PURPOSE / OWNER / …).")
    else:
        missing = [lab for lab in profile["header_required_labels"] if lab + ":" not in header]
        if missing:
            add("P110", strict, None, f"Header Comment is missing: {', '.join(missing)}.")
    control_boxes = [n for n in containers if "CONTROL" in (n.findtext("Properties/Configuration/Caption") or "").upper()]
    control_tools = [n for n in doc.nodes if key_of(n) in ("test", "message", "expect_equal")]
    if doc.kind == "workflow" or doc.kind == "app":
        if not control_boxes:
            add("P111", strict, None, "No controls container (a Tool Container whose caption contains 'Controls').")
        if not control_tools:
            add("P111", strict, None, "No Test, Message or Expect Equal tool: the workflow asserts nothing about its own output.")
        elif control_boxes and not any(doc.parent_container(t) in control_boxes for t in control_tools):
            add("P111", WARNING, None, "Test/Message tools exist but none sits inside the controls container.")

    # --- workflow properties
    if doc.props is not None:
        if prod and doc.kind != "macro" and doc.prop("CancelOnError") != "True":
            add("P113", ERROR, None, "Cancel Running Workflow on Error is off; a failed control would not stop the run.")
        if doc.prop("LayoutType") != "Horizontal":
            add("P114", WARNING, None, "LayoutType is not Horizontal.")
        for tag, label in (("MetaInfo/Description", "Description"), ("MetaInfo/Author", "Author")):
            if not (doc.props.findtext(tag) or "").strip():
                add("P115", strict, None, f"Workflow Meta Info {label} is empty.")

    # --- design rules
    for n in doc.nodes:
        tid, key, cfg = n.get("ToolID"), key_of(n), doc.config(n)
        if cfg is None:
            continue
        if key in ("input_data", "text_input", "stream_out"):
            dests = [doc.by_id.get(c.find("Destination").get("ToolID"), [None])[0] for c in outgoing.get(tid, [])]
            bad = [d for d in dests if d is not None and key_of(d) != "select"]
            if bad:
                add("P116", WARNING, tid, f"{_label(doc, n)} is not followed immediately by a Select that sets types and drops unused fields.")
        if key in ("select", "select_indb") and prod:
            unk = cfg.find("SelectFields/SelectField[@field='*Unknown']")
            if unk is not None and unk.get("selected") == "True":
                add("P117", WARNING, tid, "Select passes unknown fields through (*Unknown selected); new upstream columns will flow to outputs unnoticed.")
        for el in cfg.iter("SelectField", "FormulaField"):
            size = el.get("size") or ""
            if el.get("type") in ("V_String", "V_WString") and size.isdigit() and int(size) >= 1073741823:
                add("P118", WARNING, tid, f"Field '{el.get('field')}' is {el.get('type')} with maximum size; set a real size.")
        if key == "union":
            if cfg.findtext("ByName_ErrorMode") not in (None, "Error") and prod:
                add("P119", WARNING, tid, "Union does not error on mismatched fields; a schema drift would pass silently.")
            so = cfg.find("SetOutputOrder")
            if doc.amp and so is not None and so.get("value") != "True":
                add("P119", WARNING, tid, "Union has no output order; row order varies under AMP.")
        if key == "join":
            used = {c.find("Origin").get("Connection") for c in outgoing.get(tid, [])}
            unused = [a for a in ("Left", "Right") if a not in used]
            if unused:
                add("P120", WARNING, tid, f"Join {' and '.join(unused)} output is not connected; unmatched records would vanish without a control.")
        if key == "append_fields" and cfg.findtext("CartesianMode") == "Allow":
            add("P121", WARNING, tid, "Append Fields allows a Cartesian join.")
        if key == "write_indb" and cfg.findtext("CreateMode") not in ("Create", "Overwrite"):
            add("P122", WARNING, tid, f"Write Data In-DB CreateMode '{cfg.findtext('CreateMode')}' has not been verified against a real file.")
        if key == "connect_indb" and RX_SELECT_STAR.search(cfg.findtext("Query") or ""):
            add("P123", WARNING, tid, "SELECT * in a Connect In-DB query; list the columns you need.")
        if key == "message":
            rx = re.compile(profile.get("personal_field_pattern") or DEFAULT_PERSONAL_FIELDS)
            hits = sorted({m for m in RX_FIELD_REF.findall(cfg.findtext("MessageExpression") or "") if rx.search(m)})
            if hits:
                add("P125", strict, tid, f"Message text includes {', '.join('[' + h + ']' for h in hits)}, which looks like a personal identifier. Messages are written to logs: report a count or a non-personal key.")
        if key in ("filter", "formula", "connect_indb") and doc.kind == "workflow":
            for el, text in _text_blobs(n):
                if el.tag in ("Expression", "FormulaField", "Query") and RX_ISO_DATE.search(text):
                    add("P124", WARNING, tid, "Hardcoded date literal; parameterise it with a user constant or an interface tool.")
                    break
    return f


CONTAINER_PLUGINS = ("ToolContainer.ToolContainer", "ControlContainer.ControlContainer")


def canvas_geometry(doc: Doc) -> tuple[dict, list]:
    """Tool boxes (by ToolID) and connections as layout edges. Containers, comments and the Tab node are not tools."""
    plugins = ayx_catalog.by_plugin()
    boxes = {}
    for n in doc.nodes:
        pos = n.find("GuiSettings/Position")
        plugin = doc.plugin(n) or ""
        if pos is None or plugin.endswith(CONTAINER_PLUGINS) or plugin in ("AlteryxGuiToolkit.TextBox.TextBox", "AlteryxGuiToolkit.HtmlBox.HtmlBox") \
                or plugin.startswith("AlteryxGuiToolkit.Questions.Tab") or plugin.startswith("AlteryxGuiToolkit.Questions.Label"):
            continue
        try:
            x, y = float(pos.get("x", 0)), float(pos.get("y", 0))
            size = float(pos.get("width")) if pos.get("width") else lay.TOOL
        except ValueError:
            continue
        info = plugins.get(plugin)
        boxes[n.get("ToolID")] = lay.Box(n.get("ToolID"), x, y, size, size, info["key"] if info else None)
    edges = [lay.Edge(c.find("Origin").get("ToolID"), c.find("Origin").get("Connection"),
                      c.find("Destination").get("ToolID"), c.find("Destination").get("Connection")) for c in doc.connections]
    return boxes, edges


def _stage_number(caption: str) -> int | None:
    m = re.match(r"\s*(\d{1,2})\b", caption or "")
    return int(m.group(1)) if m else None


def check_layout(doc: Doc, profile: dict, mode: str) -> list[Finding]:
    """Is the canvas easy to follow? Left-to-right flow, few crossings, nothing overlapping or run through."""
    f: list[Finding] = []
    strict = ERROR if mode == "production" else WARNING
    add = lambda rule, sev, tid, msg: f.append(Finding(rule, sev, tid, msg))
    boxes, edges = canvas_geometry(doc)
    m = lay.metrics(edges, boxes)
    name = lambda tid: f"{_label(doc, doc.by_id[tid][0])} ({tid})" if tid in doc.by_id else tid
    line = lambda e: f"{name(e.o)} -> {name(e.d)}"
    if doc.prop("LayoutType") == "Horizontal":
        for e in m["backward"]:
            add("L301", strict, e.d, f"Connector runs right to left: {line(e)}. Move the destination to the right of its source so the flow reads one way.")
    for a, b in m["overlaps"]:
        add("L302", strict, a.id, f"{name(a.id)} and {name(b.id)} overlap on the canvas.")
    budget = lay.crossing_budget(m["connections"], profile)
    if len(m["crossings"]) > budget:
        sample = "; ".join(f"[{line(a)}] x [{line(b)}]" for a, b in m["crossings"][:4])
        add("L303", strict, None, f"{len(m['crossings'])} connectors cross (limit {budget} for {m['connections']} connections). First: {sample}. "
                                   "Reorder rows so sources line up with their targets, or split the stage into a macro.")
    seen = set()
    for e, box in m["through_tools"]:
        if (e, box.id) not in seen:
            seen.add((e, box.id))
            add("L304", strict, box.id, f"Connector {line(e)} runs through {name(box.id)}. Move one of them to another row.")
    # container geometry and stage order
    conts = []
    for n in doc.nodes:
        if (doc.plugin(n) or "").endswith(CONTAINER_PLUGINS):
            pos = n.find("GuiSettings/Position")
            try:
                conts.append((n, float(pos.get("x")), float(pos.get("y")), float(pos.get("width")), float(pos.get("height"))))
            except (TypeError, ValueError, AttributeError):
                continue
    for n, x, y, w, h in conts:
        kids = n.find("ChildNodes")
        tools = [k.get("ToolID") for k in (kids.iterfind("Node") if kids is not None else []) if k.get("ToolID") in boxes]
        for tid in tools:
            b = boxes[tid]
            if b.x < x or b.y < y or b.x + b.w > x + w or b.y + b.h > y + h:
                add("L305", WARNING, tid, f"{name(tid)} sits outside the box of its container '{n.findtext('Properties/Configuration/Caption')}'.")
        limit = int(profile.get("layout", {}).get("max_tools_per_container", 15))
        if len(tools) > limit:
            add("L307", WARNING, n.get("ToolID"), f"Container '{n.findtext('Properties/Configuration/Caption')}' holds {len(tools)} tools (limit {limit}). Split the stage or move repeated logic into a macro.")
    for i, (n1, x1, y1, w1, h1) in enumerate(conts):
        for n2, x2, y2, w2, h2 in conts[i + 1:]:
            nested = doc.parent_container(n1) is n2 or doc.parent_container(n2) is n1
            if not nested and x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1:
                add("L305", WARNING, n1.get("ToolID"), f"Containers '{n1.findtext('Properties/Configuration/Caption')}' and '{n2.findtext('Properties/Configuration/Caption')}' overlap.")
    stage = {}
    for n in doc.nodes:
        c = doc.parent_container(n)
        if c is not None:
            stage[n.get("ToolID")] = (_stage_number(c.findtext("Properties/Configuration/Caption")), c.findtext("Properties/Configuration/Caption"))
    for e in edges:
        if e.oa in lay.INTERFACE_ANCHORS or e.da in lay.INTERFACE_ANCHORS:
            continue
        so, sd = stage.get(e.o), stage.get(e.d)
        if so and sd and so[0] is not None and sd[0] is not None and sd[0] < so[0]:
            add("L306", strict, e.d, f"Data flows backwards between stages: {line(e)} goes from '{so[1]}' to '{sd[1]}'.")
    return f


def validate(path: str | Path, mode: str = "production", profile: dict | None = None, structure_only: bool = False) -> list[Finding]:
    """Return findings for one file. Raises OSError / XMLSyntaxError only via Finding S001 (never propagates)."""
    path = Path(path)
    profile = profile or ayx_catalog.load_profile()
    try:
        raw = path.read_bytes()
    except OSError as e:
        return [Finding("S000", ERROR, None, f"Cannot read file: {e}")]
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as e:
        return [Finding("S001", ERROR, None, f"File is not valid UTF-8: {e}")]
    try:
        doc = Doc(path)
    except etree.XMLSyntaxError as e:
        return [Finding("S001", ERROR, None, f"Not well-formed XML: {e}")]
    findings = check_structure(doc, profile, strict_plugins=not structure_only)
    if not structure_only and doc.root.tag == "AlteryxDocument":
        findings += check_policy(doc, profile, mode)
        findings += check_layout(doc, profile, mode)
    return findings


def render(path: Path, findings: list[Finding]) -> str:
    errors = [x for x in findings if x.severity == ERROR]
    warnings = [x for x in findings if x.severity == WARNING]
    out = [f"{path}", f"  {'FAIL' if errors else 'PASS'}: {len(errors)} error(s), {len(warnings)} warning(s)"]
    for x in errors + warnings:
        where = f"tool {x.tool_id}" if x.tool_id else "workflow"
        out.append(f"  [{x.severity.upper():7}] {x.rule} {where}: {x.message}")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Validate Alteryx workflow files (static checks only).")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--profile", choices=["production", "development"], default="production",
                    help="production (default) makes documentation and control rules errors; development makes them warnings")
    ap.add_argument("--structure-only", action="store_true", help="skip bank policy; unknown plugins become warnings")
    ap.add_argument("--target-version", help="override target_yxmd_ver from site_profile.json")
    ap.add_argument("--config", help="path to a profile JSON (default: site_profile.json beside this script)")
    ap.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON instead of the text report")
    a = ap.parse_args(argv)
    profile = ayx_catalog.load_profile(Path(a.config) if a.config else None)
    if a.target_version:
        profile["target_yxmd_ver"] = a.target_version
    results, code = [], 0
    for name in a.files:
        p = Path(name)
        findings = validate(p, a.profile, profile, a.structure_only)
        errors = sum(1 for x in findings if x.severity == ERROR)
        warnings = len(findings) - errors
        if any(x.rule == "S000" for x in findings):
            code = max(code, 2)
        elif errors or (a.strict and warnings):
            code = max(code, 1)
        results.append({"file": str(p), "passed": errors == 0, "errors": errors, "warnings": warnings, "findings": [asdict(x) for x in findings]})
        if not a.json:
            print(render(p, findings))
    if a.json:
        print(json.dumps({"profile": a.profile, "target_yxmd_ver": profile["target_yxmd_ver"], "results": results}, indent=2))
    elif len(results) > 1:
        print(f"\n{sum(r['passed'] for r in results)}/{len(results)} files passed")
    if not a.json:
        print("\nStatic checks only. Next: run with the Engine or test-open in Designer, re-save, then commit.")
    return code


if __name__ == "__main__":
    sys.exit(main())
