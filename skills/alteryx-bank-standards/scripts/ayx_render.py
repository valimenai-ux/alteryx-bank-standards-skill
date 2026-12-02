"""Draw an Alteryx workflow's canvas as an SVG, without Designer.

    python ayx_render.py workflow.yxmd                 # writes workflow.canvas.svg beside it
    python ayx_render.py workflow.yxmd -o preview.svg

Use it to look at a generated layout before handing the file over: containers, tools,
connectors and annotations are drawn where the XML puts them. Crossing connectors are drawn
in red and backward ones in orange, and the layout metrics are printed.

This is a sketch for checking readability. It is not how Designer renders the file.
"""
from __future__ import annotations

import argparse
import sys
from html import escape
from pathlib import Path

from lxml import etree

import ayx_catalog
import ayx_layout as lay
from ayx_validate import Doc, canvas_geometry

PALETTE = {"In/Out": "#2a8f5b", "Preparation": "#2f6fb5", "Join": "#7b4fb3", "Transform": "#c7702a", "Developer": "#666f7a",
           "In-Database": "#17807e", "Interface": "#8a8a2a", "Documentation": "#999999"}


def canvas(doc: Doc):
    """(tool boxes, containers, comments, edges, labels) from a parsed workflow."""
    plugins = ayx_catalog.by_plugin()
    boxes, edges = canvas_geometry(doc)
    containers, comments, labels = [], [], {}
    for n in doc.nodes:
        pos = n.find("GuiSettings/Position")
        if pos is None:
            continue
        x, y = float(pos.get("x", 0)), float(pos.get("y", 0))
        plugin = doc.plugin(n) or ""
        info = plugins.get(plugin)
        if plugin.endswith(("ToolContainer.ToolContainer", "ControlContainer.ControlContainer")):
            containers.append((x, y, float(pos.get("width", 100)), float(pos.get("height", 100)),
                               n.findtext("Properties/Configuration/Caption") or "", n.find("Properties/Configuration/Style")))
        elif plugin == "AlteryxGuiToolkit.TextBox.TextBox":
            comments.append((x, y, float(pos.get("width", 200)), float(pos.get("height", 60)), n.findtext("Properties/Configuration/Text") or ""))
        elif n.get("ToolID") in boxes:
            key = info["key"] if info else None
            name = info["name"] if info else (Path((doc.macro(n) or "macro").replace("\\", "/")).stem if doc.macro(n) else plugin.split(".")[-1])
            palette = ayx_catalog.tool(key)["palette"] if key else ""
            ann = n.find("Properties/Annotation")
            text = "" if ann is None else ((ann.findtext("AnnotationText") or "").strip() or (ann.findtext("Name") or "").strip())
            labels[n.get("ToolID")] = (name, palette, text)
    return boxes, containers, comments, edges, labels


def _wrap(text: str, width: int, lines: int) -> list[str]:
    out, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width and cur:
            out.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][: width - 1] + "…"
    return out


def render(path: str | Path) -> tuple[str, dict]:
    doc = Doc(Path(path))
    boxes, containers, comments, edges, labels = canvas(doc)
    m = lay.metrics(edges, boxes)
    crossing = {id(e) for pair in m["crossings"] for e in pair}
    backward = {id(e) for e in m["backward"]}
    xs = [b.x for b in boxes.values()] + [c[0] for c in containers] + [c[0] for c in comments] + [0]
    ys = [b.y for b in boxes.values()] + [c[1] for c in containers] + [c[1] for c in comments] + [0]
    xe = [b.x + b.w + 90 for b in boxes.values()] + [c[0] + c[2] for c in containers] + [c[0] + c[2] for c in comments]
    ye = [b.y + b.h + 60 for b in boxes.values()] + [c[1] + c[3] for c in containers] + [c[1] + c[3] for c in comments]
    x0, y0, x1, y1 = min(xs) - 20, min(ys) - 20, max(xe) + 20, max(ye) + 20
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" width="{x1 - x0}" height="{y1 - y0}" font-family="Helvetica, Arial, sans-serif">',
         f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#ffffff"/>']
    for x, y, w, h, caption, style in containers:
        fill = style.get("FillColor") if style is not None else "#ecf2f2"
        stroke = style.get("BorderColor") if style is not None else "#314c4a"
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" fill-opacity="0.55" stroke="{stroke}" stroke-width="1.2"/>')
        o.append(f'<text x="{x + 10}" y="{y + 18}" font-size="13" font-weight="bold" fill="{stroke}">{escape(caption)}</text>')
    for x, y, w, h, text in comments:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fffef2" stroke="#b8b28a"/>')
        for i, line in enumerate(text.splitlines()[: int(h // 13)]):
            o.append(f'<text x="{x + 6}" y="{y + 14 + i * 13}" font-size="9.5" fill="#333">{escape(line[:150])}</text>')
    for e in edges:
        if e.o not in boxes or e.d not in boxes:
            continue
        (ax, ay), (bx, by) = lay.endpoints(e, boxes)
        iface = e.oa in lay.INTERFACE_ANCHORS or e.da in lay.INTERFACE_ANCHORS
        colour = "#d21f1f" if id(e) in crossing else "#e08a00" if id(e) in backward else "#9aa0a6" if iface else "#3c4043"
        bend = max(30.0, abs(bx - ax) / 2)
        dash = ' stroke-dasharray="4 3"' if iface else ""
        o.append(f'<path d="M{ax},{ay} C{ax + bend},{ay} {bx - bend},{by} {bx},{by}" fill="none" stroke="{colour}" stroke-width="1.4"{dash}/>')
    for tid, b in boxes.items():
        name, palette, text = labels[tid]
        fill = PALETTE.get(palette, "#4a4a4a")
        o.append(f'<rect x="{b.x}" y="{b.y}" width="{b.w}" height="{b.h}" rx="7" fill="{fill}"/>')
        short = name if len(name) <= 7 else "".join(w[0] for w in name.replace("-", " ").split())[:5] if " " in name else name[:6] + "."
        o.append(f'<text x="{b.x + b.w / 2}" y="{b.y + b.h / 2 + 3}" font-size="8.5" fill="#fff" text-anchor="middle">{escape(short)}</text>')
        o.append(f'<text x="{b.x + b.w / 2}" y="{b.y - 3}" font-size="7.5" fill="#777" text-anchor="middle">{escape(tid)}</text>')
        for i, line in enumerate(_wrap(text, 24, 3)):
            o.append(f'<text x="{b.x + b.w / 2}" y="{b.y + b.h + 11 + i * 10}" font-size="8" fill="#222" text-anchor="middle">{escape(line)}</text>')
    o.append("</svg>")
    return "\n".join(o), m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Render an Alteryx workflow canvas to SVG and print layout metrics.")
    ap.add_argument("file")
    ap.add_argument("-o", "--out")
    a = ap.parse_args(argv)
    try:
        svg, m = render(a.file)
    except (OSError, etree.XMLSyntaxError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    out = Path(a.out) if a.out else Path(a.file).with_suffix(".canvas.svg")
    out.write_text(svg, encoding="utf-8")
    print(f"{out}\n  connections {m['connections']}, crossings {len(m['crossings'])}, backward {len(m['backward'])}, "
          f"overlapping tools {len(m['overlaps'])}, lines through tools {len(m['through_tools'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
