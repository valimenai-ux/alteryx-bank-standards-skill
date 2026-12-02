"""Tool catalog loader and markdown generator.

catalog.json is the single source of truth for plugin strings, engine entry
points, anchor names and Configuration templates. references/tool-catalog.md is
generated from it:

    python ayx_catalog.py --markdown > ../references/tool-catalog.md
"""
from __future__ import annotations

import argparse
import json
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG_PATH = HERE / "catalog.json"
PROFILE_PATH = HERE / "site_profile.json"

DEFAULT_PROFILE = {
    "target_yxmd_ver": "2025.1",
    "approved_indb_connections": [],
    "allow_plugins": [],
    "header_required_labels": ["PURPOSE", "OWNER", "INPUTS", "OUTPUTS", "SCHEDULE", "CONTROLS", "EUC/MRM ID", "CHANGE LOG"],
    "layout": {"max_crossings": 2, "max_crossings_per_connection": 0.05, "max_tools_per_container": 15},
}


@lru_cache(maxsize=1)
def load() -> dict:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def load_profile(path: Path | None = None) -> dict:
    profile = dict(DEFAULT_PROFILE)
    p = path or PROFILE_PATH
    if p.exists():
        profile.update(json.loads(p.read_text(encoding="utf-8")))
    return profile


def tool(key: str) -> dict:
    tools = load()["tools"]
    if key not in tools:
        raise KeyError(f"'{key}' is not in the catalog. Never invent a tool: request a golden template instead.")
    return tools[key]


@lru_cache(maxsize=1)
def by_plugin() -> dict:
    """plugin string -> {key, inputs, outputs, ...} for every curated and recognised plugin."""
    cat = load()
    out = {}
    for plugin, k in cat["known_plugins"].items():
        out[plugin] = {"key": None, "name": k["name"], "inputs": list(k["inputs"]), "outputs": list(k["outputs"]), "curated": False}
    for key, t in cat["tools"].items():
        if not t["plugin"]:
            continue
        known = out.get(t["plugin"], {"inputs": [], "outputs": []})
        out[t["plugin"]] = {
            "key": key,
            "name": t["name"],
            "inputs": sorted(set(t["inputs"]) | set(known["inputs"])),
            "outputs": sorted(set(t["outputs"]) | set(known["outputs"])),
            "curated": True,
            "entry_point": t["entry_point"],
            "engine_dll": t["engine_dll"],
            "gui_only": t["gui_only"],
            "restricted": t["restricted"],
            "named_inputs": t["named_inputs"],
            "status": t["status"],
        }
    return out


def parse_version(v: str | None) -> tuple:
    try:
        return tuple(int(x) for x in (v or "").split(".")[:2])
    except ValueError:
        return ()


STATUS_LABEL = {
    "real-file": "VERIFIED (real files)",
    "partial": "PARTLY VERIFIED",
    "official-reference": "OFFICIAL REFERENCE ONLY",
    "unverified": "UNVERIFIED",
}


def render_markdown() -> str:
    cat = load()
    m = cat["meta"]
    lines = [
        "# Tool catalog",
        "",
        "Generated from `scripts/catalog.json` by `scripts/ayx_catalog.py --markdown`. Do not edit by hand: change the JSON and regenerate.",
        "",
        f"Evidence corpus: {m['corpus']}.",
        f"Official reference: {m['official_reference']}.",
        "",
        "## How to read the status",
        "",
        "| Status | Meaning |",
        "|---|---|",
    ]
    for k, v in m["status_values"].items():
        lines.append(f"| {STATUS_LABEL[k]} | {v[0].upper() + v[1:]}. |")
    lines += [
        "",
        "Rules that apply to every tool:",
        "",
        "- Any tool can receive an `Action` connection from an Action tool, and some receive `Question` directly from an interface tool.",
        "- `{placeholders}` in templates are yours to fill. Everything else is copied from Designer-saved files.",
        "- A golden template from the installed Designer version outranks everything on this page.",
        "- If a tool or option is not here, stop and request a golden template. Do not guess.",
        "",
        "## Summary",
        "",
        "| Tool | Plugin | Engine entry point | Inputs | Outputs | Status | Files |",
        "|---|---|---|---|---|---|---|",
    ]
    for key, t in cat["tools"].items():
        eng = t["entry_point"] or ("none (GUI only)" if t["gui_only"] else "unknown")
        lines.append(
            f"| {t['name']} | `{t['plugin'] or 'UNVERIFIED'}` | {eng} | {', '.join(t['inputs']) or 'none'} | "
            f"{', '.join(t['outputs']) or 'none'} | {STATUS_LABEL[t['status']]} | {t['evidence']['real_files']} |"
        )
    palette = None
    for key, t in cat["tools"].items():
        if t["palette"] != palette:
            palette = t["palette"]
            lines += ["", f"## {palette}"]
        lines += ["", f"### {t['name']} (`{key}`)", ""]
        lines.append(f"- Status: **{STATUS_LABEL[t['status']]}**, seen in {t['evidence']['real_files']} real files.")
        lines.append(f"- Plugin: `{t['plugin'] or 'UNVERIFIED'}`")
        if t["gui_only"]:
            lines.append("- Engine: none. This is a GUI object with no `EngineSettings` element.")
        elif t["entry_point"]:
            lines.append(f"- Engine: `EngineDll=\"{t['engine_dll']}\" EngineDllEntryPoint=\"{t['entry_point']}\"`")
        else:
            lines.append("- Engine: unknown.")
        ic, oc = t["evidence"]["input_anchor_counts"], t["evidence"]["output_anchor_counts"]
        lines.append("- Input anchors: " + (", ".join(f"`{a}`" + (f" ({ic[a]})" if a in ic else "") for a in t["inputs"]) or "none"))
        lines.append("- Output anchors: " + (", ".join(f"`{a}`" + (f" ({oc[a]})" if a in oc else "") for a in t["outputs"]) or "none"))
        only = t["evidence"]["anchors_from_official_reference_only"]
        if only:
            lines.append(f"- Anchors named in Alteryx's reference but not seen connected in any real file: {', '.join('`' + a + '`' for a in only)}.")
        if t["named_inputs"]:
            lines.append("- Incoming connections carry `name=\"#1\"`, `name=\"#2\"`… on the `<Connection>` element.")
        if t["restricted"]:
            label = {"prohibited": "Prohibited by policy.", "approval": "Needs written approval; the validator fails it unless allow-listed.", "no-prod": "Not allowed in the production profile."}[t["restricted"]]
            lines.append(f"- Policy: {label}")
        if t["amp"]:
            lines.append(f"- AMP: {t['amp']}")
        if t["notes"]:
            lines.append(f"- Notes: {t['notes']}")
        if t["config_template"]:
            lines += ["", "```xml", t["config_template"], "```"]
        if t["common_mistakes"]:
            lines += ["", "Common mistakes:", ""] + [f"- {x}" for x in t["common_mistakes"]]
    lines += [
        "",
        "## Recognised plugins outside the curated list",
        "",
        "The validator recognises these plugin strings and anchor names, taken from Alteryx's tool reference and from real files. They have no template here, so generating them needs a golden template.",
        "",
        "| Plugin | Inputs | Outputs | Source |",
        "|---|---|---|---|",
    ]
    curated = {t["plugin"] for t in cat["tools"].values()}
    for plugin, k in cat["known_plugins"].items():
        if plugin in curated:
            continue
        lines.append(f"| `{plugin}` | {', '.join(k['inputs']) or 'none'} | {', '.join(k['outputs']) or 'none'} | {k['source']} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--markdown", action="store_true", help="print references/tool-catalog.md")
    ap.add_argument("--tool", help="print one catalog entry as JSON")
    a = ap.parse_args()
    if a.tool:
        print(json.dumps(tool(a.tool), indent=2))
    else:
        print(render_markdown(), end="")


if __name__ == "__main__":
    main()
