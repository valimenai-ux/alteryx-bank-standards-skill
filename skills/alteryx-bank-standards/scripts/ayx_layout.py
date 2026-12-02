"""Canvas geometry shared by the builder, the validator and the renderer.

A workflow is easy to follow when its connectors run left to right, rarely cross, never pass
through another tool, and tools do not overlap. This module measures exactly that.

Connectors are modelled as the smooth curve Designer draws: leaving the origin anchor
horizontally and arriving at the destination anchor horizontally. The curve is sampled into a
short polyline for the geometry tests. It is an approximation of Designer's rendering, but it
ranks layouts the same way a reader's eye does.

Anchor order (which output sits above which) is how Designer draws horizontal layouts. It is
not stored in the XML, so it comes from product behaviour rather than from file evidence.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

TOOL = 42          # tool icon is 42 x 42 canvas units
ANCHOR_STEP = 12   # vertical distance between stacked anchors on one side of a tool

# top-to-bottom order of anchors on one side, keyed by catalog key
OUTPUT_ORDER = {
    "filter": ["True", "False"], "filter_indb": ["True", "False"],
    "join": ["Left", "Join", "Right"],
    "unique": ["Unique", "Duplicates"],
}
INPUT_ORDER = {
    "join": ["Left", "Right"], "join_indb": ["Left", "Right"],
    "append_fields": ["Targets", "Source"], "find_replace": ["Targets", "Source"],
    "expect_equal": ["Expected", "Actual"],
}
INTERFACE_ANCHORS = {"Question", "Action", "Question Input", "Condition", "True Condition", "False Condition"}


@dataclass(frozen=True)
class Box:
    id: str
    x: float
    y: float
    w: float = TOOL
    h: float = TOOL
    key: str | None = None      # catalog key, when known


@dataclass(frozen=True)
class Edge:
    o: str
    oa: str
    d: str
    da: str


def anchor_dy(key: str | None, anchor: str, side: str) -> float:
    order = (OUTPUT_ORDER if side == "out" else INPUT_ORDER).get(key or "")
    if not order or anchor not in order:
        return 0.0
    return (order.index(anchor) - (len(order) - 1) / 2) * ANCHOR_STEP


def endpoints(e: Edge, boxes: dict[str, Box]) -> tuple[tuple[float, float], tuple[float, float]]:
    o, d = boxes[e.o], boxes[e.d]
    return ((o.x + o.w, o.y + o.h / 2 + anchor_dy(o.key, e.oa, "out")),
            (d.x, d.y + d.h / 2 + anchor_dy(d.key, e.da, "in")))


def path(e: Edge, boxes: dict[str, Box], steps: int = 9) -> list[tuple[float, float]]:
    """The connector as a polyline: a cubic curve with horizontal tangents at both ends."""
    (ax, ay), (bx, by) = endpoints(e, boxes)
    if abs(ay - by) < 0.5:
        return [(ax, ay), (bx, by)]
    bend = max(30.0, abs(bx - ax) / 2)
    c1, c2 = (ax + bend, ay), (bx - bend, by)
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        pts.append((u ** 3 * ax + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * bx,
                    u ** 3 * ay + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * by))
    return pts


def _bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def paths_cross(p, q) -> bool:
    a, b = _bbox(p), _bbox(q)
    if a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1]:
        return False
    return any(segments_cross(p[i], p[i + 1], q[j], q[j + 1]) for i in range(len(p) - 1) for j in range(len(q) - 1))


def path_hits_box(p, b: Box) -> bool:
    x0, y0, x1, y1 = _bbox(p)
    if x1 < b.x or x0 > b.x + b.w or y1 < b.y or y0 > b.y + b.h:
        return False
    return any(segment_hits_box(p[i], p[i + 1], b) for i in range(len(p) - 1))


def same_anchor(e1: Edge, e2: Edge) -> bool:
    """Two lines that leave or enter the same anchor fan out; they are not a crossing."""
    return (e1.o == e2.o and e1.oa == e2.oa) or (e1.d == e2.d and e1.da == e2.da)


def _orient(a, b, c) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def segments_cross(p1, p2, p3, p4) -> bool:
    """True when the segments cross, including one segment's end landing on the other's interior.

    Paths are sampled curves, so a real crossing can fall exactly on a sample point; counting only
    strict crossings would miss the symmetric X that two swapped rows make on a regular grid.
    """
    d1, d2 = _orient(p3, p4, p1), _orient(p3, p4, p2)
    d3, d4 = _orient(p1, p2, p3), _orient(p1, p2, p4)
    a, b = d1 * d2, d3 * d4
    return (a < 0 and b < 0) or (a < 0 and b == 0) or (a == 0 and b < 0)


def segment_hits_box(p1, p2, b: Box, shrink: float = 6) -> bool:
    """True when the segment passes through the box interior (Liang-Barsky clip on a slightly shrunk box)."""
    x0, y0, x1, y1 = b.x + shrink, b.y + shrink, b.x + b.w - shrink, b.y + b.h - shrink
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, p1[0] - x0), (dx, x1 - p1[0]), (-dy, p1[1] - y0), (dy, y1 - p1[1])):
        if p == 0:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            if t > t1:
                return False
            t0 = max(t0, t)
        else:
            if t < t0:
                return False
            t1 = min(t1, t)
    return t0 < t1


def crossings(edges: list[Edge], boxes: dict[str, Box]) -> list[tuple[Edge, Edge]]:
    pts = [(e, path(e, boxes)) for e in edges if e.o in boxes and e.d in boxes]
    return [(e1, e2) for (e1, p), (e2, q) in combinations(pts, 2) if not same_anchor(e1, e2) and paths_cross(p, q)]


def backward(edges: list[Edge], boxes: dict[str, Box]) -> list[Edge]:
    """Connectors whose destination is not to the right of their origin."""
    return [e for e in edges if e.o in boxes and e.d in boxes and boxes[e.d].x < boxes[e.o].x + boxes[e.o].w]


def overlaps(boxes: dict[str, Box], pad: float = 4) -> list[tuple[Box, Box]]:
    out = []
    for a, b in combinations(boxes.values(), 2):
        if a.x < b.x + b.w + pad and b.x < a.x + a.w + pad and a.y < b.y + b.h + pad and b.y < a.y + a.h + pad:
            out.append((a, b))
    return out


def through_tools(edges: list[Edge], boxes: dict[str, Box]) -> list[tuple[Edge, Box]]:
    out = []
    for e in edges:
        if e.o not in boxes or e.d not in boxes:
            continue
        p = path(e, boxes)
        out += [(e, box) for box in boxes.values() if box.id not in (e.o, e.d) and path_hits_box(p, box)]
    return out


def label_zone(b: Box) -> Box:
    """Where Designer prints a tool's annotation: a band under the icon, wider than the icon."""
    return Box(b.id, b.x - 36, b.y + b.h + 2, b.w + 72, 34, b.key)


def crossing_budget(n_edges: int, profile: dict | None = None) -> int:
    """How many connector crossings a canvas may have before it counts as tangled."""
    lay = (profile or {}).get("layout", {})
    return int(lay.get("max_crossings", 2)) + int(n_edges * float(lay.get("max_crossings_per_connection", 0.05)))


def metrics(edges: list[Edge], boxes: dict[str, Box]) -> dict:
    data = [e for e in edges if e.oa not in INTERFACE_ANCHORS and e.da not in INTERFACE_ANCHORS]
    return {
        "connections": len(data),
        "crossings": crossings(data, boxes),
        "backward": backward(data, boxes),
        "overlaps": overlaps(boxes),
        "through_tools": through_tools(data, boxes),
    }
