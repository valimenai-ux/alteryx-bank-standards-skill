"""Semantic diff for Alteryx workflow files: ignores canvas positions and cached metadata.

    python ayx_semantic_diff.py old.yxmd new.yxmd          # human report
    python ayx_semantic_diff.py --json old.yxmd new.yxmd
    python ayx_semantic_diff.py --textconv file.yxmd       # canonical text for `git diff`

Git setup (once per clone):

    git config diff.ayx.textconv "python skills/alteryx-bank-standards/scripts/ayx_semantic_diff.py --textconv"
    printf '*.yxmd diff=ayx\n*.yxmc diff=ayx\n*.yxwz diff=ayx\n' >> .gitattributes

Ignored: Position, node MetaInfo (cached schema), DefaultAnnotationText, Designer temp paths,
ZoomLevel, WorkflowId and Telemetry. Everything else counts: plugin, engine settings,
configuration, annotation, container membership, connections and workflow properties.

Exit codes: 0 = no semantic difference, 1 = differences, 2 = a file could not be parsed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from lxml import etree

PARSER = etree.XMLParser(resolve_entities=False, no_network=True, remove_blank_text=True)
IGNORED_CONFIG_TAGS = {"TempFile", "CurrentTempFile", "TempFileDataProfiling", "CacheKey", "DataFromCache"}
IGNORED_ROOT_PROPS = {"ZoomLevel"}
IGNORED_META = {"WorkflowId", "Telemetry"}


def _canon(el) -> str:
    """Stable one-line text for an element: attributes sorted, insignificant whitespace dropped."""
    if el is None:
        return ""
    parts = []

    def walk(e, depth):
        if not isinstance(e.tag, str) or e.tag in IGNORED_CONFIG_TAGS:
            return
        attrs = "".join(f' {k}="{v}"' for k, v in sorted(e.attrib.items()))
        text = (e.text or "").strip()
        parts.append(f"{'  ' * depth}<{e.tag}{attrs}>{text}")
        for ch in e:
            walk(ch, depth + 1)

    walk(el, 0)
    return "\n".join(parts)


def _iter_nodes(root):
    def walk(parent):
        for n in parent.iterfind("Node"):
            yield n
            kids = n.find("ChildNodes")
            if kids is not None:
                yield from walk(kids)
    nodes = root.find("Nodes")
    if nodes is not None:
        yield from walk(nodes)


def model(path: str | Path) -> dict:
    root = etree.parse(str(path), PARSER).getroot()
    tools = {}
    for n in _iter_nodes(root):
        gs, es = n.find("GuiSettings"), n.find("EngineSettings")
        parent = n.getparent()
        container = parent.getparent().get("ToolID") if parent is not None and parent.tag == "ChildNodes" else None
        ann = n.find("Properties/Annotation")
        tools[n.get("ToolID")] = {
            "plugin": (gs.get("Plugin") if gs is not None else None) or (f"macro:{es.get('Macro')}" if es is not None and es.get("Macro") else None),
            "engine": "" if es is None else "|".join(f"{k}={v}" for k, v in sorted(es.attrib.items())),
            "container": container,
            "annotation": "" if ann is None else " / ".join(x for x in ((ann.findtext("Name") or "").strip(), (ann.findtext("AnnotationText") or "").strip()) if x),
            "config": _canon(n.find("Properties/Configuration")),
        }
    conns = set()
    for c in root.iterfind("Connections/Connection"):
        o, d = c.find("Origin"), c.find("Destination")
        if o is None or d is None:
            continue
        conns.add((o.get("ToolID"), o.get("Connection"), d.get("ToolID"), d.get("Connection"), c.get("name") or "", c.get("Wireless") or ""))
    props = {}
    p = root.find("Properties")
    if p is not None:
        for ch in p:
            if not isinstance(ch.tag, str) or ch.tag in IGNORED_ROOT_PROPS:
                continue
            if ch.tag == "MetaInfo":
                clone = etree.fromstring(etree.tostring(ch))
                for bad in list(clone):
                    if bad.tag in IGNORED_META:
                        clone.remove(bad)
                props[ch.tag] = _canon(clone)
            else:
                props[ch.tag] = _canon(ch)
    root_attrs = {k: v for k, v in root.attrib.items()}
    return {"root": root_attrs, "tools": tools, "connections": conns, "properties": props}


def _label(t: dict) -> str:
    name = (t["plugin"] or "?").split(".")[-1]
    return f"{name}" + (f" \"{t['annotation']}\"" if t["annotation"] else "")


def _conn(c) -> str:
    return f"{c[0]}:{c[1]} -> {c[2]}:{c[3]}" + (f" [{c[4]}]" if c[4] else "") + (" (wireless)" if c[5] else "")


def diff(a: dict, b: dict) -> dict:
    out = {"root": [], "tools_added": [], "tools_removed": [], "tools_changed": [], "connections_added": [], "connections_removed": [], "properties_changed": []}
    for k in sorted(set(a["root"]) | set(b["root"])):
        if a["root"].get(k) != b["root"].get(k):
            out["root"].append({"attribute": k, "old": a["root"].get(k), "new": b["root"].get(k)})
    ids = lambda m: sorted(m["tools"], key=lambda x: (not str(x).isdigit(), int(x) if str(x).isdigit() else 0, str(x)))
    for tid in ids(b):
        if tid not in a["tools"]:
            out["tools_added"].append({"tool_id": tid, "tool": _label(b["tools"][tid])})
    for tid in ids(a):
        if tid not in b["tools"]:
            out["tools_removed"].append({"tool_id": tid, "tool": _label(a["tools"][tid])})
        else:
            ta, tb = a["tools"][tid], b["tools"][tid]
            changes = []
            for field in ("plugin", "engine", "container", "annotation"):
                if ta[field] != tb[field]:
                    changes.append({"field": field, "old": ta[field], "new": tb[field]})
            if ta["config"] != tb["config"]:
                la, lb = ta["config"].splitlines(), tb["config"].splitlines()
                removed = [x.strip() for x in la if x not in lb]
                added = [x.strip() for x in lb if x not in la]
                changes.append({"field": "configuration", "old": removed, "new": added})
            if changes:
                out["tools_changed"].append({"tool_id": tid, "tool": _label(tb), "changes": changes})
    out["connections_added"] = [_conn(c) for c in sorted(b["connections"] - a["connections"])]
    out["connections_removed"] = [_conn(c) for c in sorted(a["connections"] - b["connections"])]
    for k in sorted(set(a["properties"]) | set(b["properties"])):
        if a["properties"].get(k) != b["properties"].get(k):
            out["properties_changed"].append({"property": k, "old": a["properties"].get(k), "new": b["properties"].get(k)})
    return out


def is_empty(d: dict) -> bool:
    return not any(d.values())


def render(d: dict) -> str:
    if is_empty(d):
        return "No semantic differences (layout and cached metadata are ignored)."
    lines = []
    for r in d["root"]:
        lines.append(f"root @{r['attribute']}: {r['old']!r} -> {r['new']!r}")
    for t in d["tools_added"]:
        lines.append(f"+ tool {t['tool_id']}: {t['tool']}")
    for t in d["tools_removed"]:
        lines.append(f"- tool {t['tool_id']}: {t['tool']}")
    for t in d["tools_changed"]:
        lines.append(f"~ tool {t['tool_id']}: {t['tool']}")
        for c in t["changes"]:
            if c["field"] == "configuration":
                lines += [f"    - {x}" for x in c["old"]] + [f"    + {x}" for x in c["new"]]
            else:
                lines.append(f"    {c['field']}: {c['old']!r} -> {c['new']!r}")
    lines += [f"+ connection {c}" for c in d["connections_added"]] + [f"- connection {c}" for c in d["connections_removed"]]
    for p in d["properties_changed"]:
        old = re.sub(r"\s+", " ", p["old"] or "(absent)")
        new = re.sub(r"\s+", " ", p["new"] or "(absent)")
        lines.append(f"~ property {p['property']}:\n    - {old}\n    + {new}")
    return "\n".join(lines)


def textconv(path: str | Path) -> str:
    m = model(path)
    lines = ["# canonical Alteryx workflow (positions and cached metadata removed)", "[root] " + " ".join(f"{k}={v}" for k, v in sorted(m["root"].items()))]
    for tid in sorted(m["tools"], key=lambda x: int(x) if str(x).isdigit() else 0):
        t = m["tools"][tid]
        lines.append(f"[tool {tid}] {t['plugin']} container={t['container']} engine={t['engine']}")
        if t["annotation"]:
            lines.append(f"  annotation: {t['annotation']}")
        lines += ["  " + x for x in t["config"].splitlines()]
    lines += [f"[connection] {_conn(c)}" for c in sorted(m["connections"])]
    for k in sorted(m["properties"]):
        lines.append(f"[property {k}]")
        lines += ["  " + x for x in m["properties"][k].splitlines()]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Semantic diff for Alteryx workflow files.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--textconv", action="store_true", help="print canonical text for one file (git textconv driver)")
    a = ap.parse_args(argv)
    try:
        if a.textconv:
            if len(a.files) != 1:
                ap.error("--textconv takes exactly one file")
            sys.stdout.write(textconv(a.files[0]))
            return 0
        if len(a.files) != 2:
            ap.error("give two files to compare")
        d = diff(model(a.files[0]), model(a.files[1]))
    except (OSError, etree.XMLSyntaxError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(json.dumps(d, indent=2) if a.json else render(d))
    return 0 if is_empty(d) else 1


if __name__ == "__main__":
    sys.exit(main())
