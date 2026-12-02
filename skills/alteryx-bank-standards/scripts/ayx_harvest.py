"""Harvest tool evidence from Designer-saved workflow files and compare it with the catalog.

    python ayx_harvest.py golden_templates/                      # summary + differences from catalog.json
    python ayx_harvest.py golden_templates/ --plugin LockInOutput --samples 5
    python ayx_harvest.py some_folder/ --json > evidence.json

This is how the catalog gets corrected: point it at files saved by the installed Designer
(the golden templates), read the "differences" section, and update catalog.json by hand.
It only reads. Sample configurations have credentials and local paths redacted, but treat
its output as sensitive anyway and do not paste it anywhere public.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from lxml import etree

import ayx_catalog
from ayx_validate import Doc

EXTENSIONS = (".yxmd", ".yxmc", ".yxwz")
INTERFACE = {"Action", "Question", "Question Input", "Condition"}
REDACT = [
    (re.compile(r"(?i)(pwd|password|passwd|secret|token|api[_-]?key|private[_-]?key|uid|user)\s*=\s*[^;\s\"'<|]+"), r"\1=<REDACTED>"),
    (re.compile(r"(?s)<Passwords>.+?</Passwords>"), "<Passwords><REDACTED></Passwords>"),
    (re.compile(r"(?i)[a-z]:\\[^<\"|]*"), "<LOCAL PATH>"),
    (re.compile(r"(?i)\\\\[a-z0-9_.$-]+\\[^<\"|]*"), "<UNC PATH>"),
    (re.compile(r"c\.cid\.[0-9a-fA-F-]{8,}"), "c.cid.<CONNECTION ID>"),
]


def redact(text: str) -> str:
    for rx, repl in REDACT:
        text = rx.sub(repl, text)
    return re.sub(r"\s+", " ", text).strip()


def harvest(folder: str | Path) -> dict:
    """Per plugin (or 'macro:<file>'): files seen, engine settings, anchors used, option values, sample configurations."""
    found: dict[str, dict] = {}
    files = unreadable = 0
    versions: Counter = Counter()
    for path in sorted(Path(folder).rglob("*")):
        if path.suffix.lower() not in EXTENSIONS or not path.is_file():
            continue
        try:
            doc = Doc(path)
        except (etree.XMLSyntaxError, OSError):
            unreadable += 1
            continue
        files += 1
        versions[doc.root.get("yxmdVer") or "?"] += 1
        key_of = {}
        for n in doc.nodes:
            plugin, macro = doc.plugin(n), doc.macro(n)
            key = plugin or (f"macro:{Path(macro.replace(chr(92), '/')).name}" if macro else None)
            if key is None:
                continue
            key_of[n.get("ToolID")] = key
            rec = found.setdefault(key, {"files": set(), "engine": Counter(), "inputs": Counter(), "outputs": Counter(),
                                         "named_inputs": 0, "values": defaultdict(Counter), "samples": {}})
            rec["files"].add(str(path))
            es = n.find("EngineSettings")
            rec["engine"][(es.get("EngineDll"), es.get("EngineDllEntryPoint")) if es is not None else (None, None)] += 1
            cfg = doc.config(n)
            if cfg is not None:
                text = redact(etree.tostring(cfg, encoding="unicode"))
                shape = re.sub(r'"[^"]*"', '""', re.sub(r">[^<]+<", "><", text))
                rec["samples"].setdefault(shape, text)
                for el in cfg.iter():
                    if isinstance(el.tag, str) and len(el) == 0 and el.text and len(el.text.strip()) <= 24 and re.fullmatch(r"[A-Za-z][A-Za-z0-9_ ]*", el.text.strip()):
                        rec["values"][el.tag][el.text.strip()] += 1        # short enumerated option values, e.g. CreateMode
        for c in doc.connections:
            o, d = c.find("Origin"), c.find("Destination")
            if o.get("ToolID") in key_of:
                found[key_of[o.get("ToolID")]]["outputs"][o.get("Connection")] += 1
            if d.get("ToolID") in key_of:
                rec = found[key_of[d.get("ToolID")]]
                rec["inputs"][d.get("Connection")] += 1
                rec["named_inputs"] += bool(c.get("name"))
    return {"files": files, "unreadable": unreadable, "versions": dict(versions), "plugins": found}


def differences(found: dict) -> list[str]:
    """What the files show that catalog.json does not say, or says differently."""
    known = ayx_catalog.by_plugin()
    out = []
    for key, rec in sorted(found["plugins"].items()):
        if key.startswith("macro:"):
            continue
        info = known.get(key)
        if info is None:
            out.append(f"NEW PLUGIN   {key}: engine {dict(rec['engine'])}, inputs {dict(rec['inputs'])}, outputs {dict(rec['outputs'])}")
            continue
        for side in ("inputs", "outputs"):
            extra = sorted(a for a in rec[side] if a not in info[side] and not (side == "inputs" and a in INTERFACE))
            if extra:
                out.append(f"NEW ANCHOR   {info['name']} ({key}): {side[:-1]} anchor(s) {extra} not in the catalog")
        if info.get("curated") and not info.get("gui_only") and info.get("entry_point"):
            seen = {ep for (_, ep), _n in rec["engine"].items() if ep}
            if seen and info["entry_point"] not in seen:
                out.append(f"ENGINE       {info['name']} ({key}): catalog says {info['entry_point']}, files say {sorted(seen)}")
        if not info.get("curated"):
            out.append(f"NO TEMPLATE  {info['name']} ({key}): recognised but has no template; seen in {len(rec['files'])} file(s)")
    return out


def report(found: dict, plugin: str | None, samples: int) -> str:
    lines = [f"{found['files']} files read, {found['unreadable']} unreadable. yxmdVer: {found['versions']}", ""]
    for key, rec in sorted(found["plugins"].items()):
        if plugin and plugin.lower() not in key.lower():
            continue
        engine = ", ".join(f"{dll}:{ep} x{n}" if ep else f"no engine x{n}" for (dll, ep), n in rec["engine"].most_common())
        lines.append(f"{key}  [{len(rec['files'])} file(s)]")
        lines.append(f"  engine  {engine}")
        lines.append(f"  inputs  {dict(rec['inputs'])}{'  (named connections)' if rec['named_inputs'] else ''}")
        lines.append(f"  outputs {dict(rec['outputs'])}")
        if plugin:
            for tag, vals in sorted(rec["values"].items()):
                lines.append(f"  <{tag}> values: {dict(vals.most_common(12))}")
            for i, text in enumerate(list(rec["samples"].values())[:samples], 1):
                lines.append(f"  sample {i}: {text[:1600]}")
    diff = differences(found)
    lines += ["", f"Differences from catalog.json ({len(diff)}):"] + [f"  {d}" for d in diff]
    if not diff:
        lines.append("  none")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Harvest tool evidence from workflow files and compare with the catalog.")
    ap.add_argument("folder")
    ap.add_argument("--plugin", help="only plugins whose string contains this text; also prints option values and samples")
    ap.add_argument("--samples", type=int, default=3, help="distinct Configuration shapes to print per plugin (with --plugin)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not Path(a.folder).is_dir():
        print(f"error: {a.folder} is not a folder", file=sys.stderr)
        return 2
    found = harvest(a.folder)
    if a.json:
        plain = {k: {"files": len(r["files"]), "engine": [[dll, ep, n] for (dll, ep), n in r["engine"].items()], "inputs": dict(r["inputs"]),
                     "outputs": dict(r["outputs"]), "named_inputs": r["named_inputs"], "values": {t: dict(v) for t, v in r["values"].items()},
                     "samples": list(r["samples"].values())[: a.samples]} for k, r in found["plugins"].items()}
        print(json.dumps({"files": found["files"], "unreadable": found["unreadable"], "versions": found["versions"],
                          "plugins": plain, "differences": differences(found)}, indent=2))
    else:
        print(report(found, a.plugin, a.samples))
    return 0


if __name__ == "__main__":
    sys.exit(main())
