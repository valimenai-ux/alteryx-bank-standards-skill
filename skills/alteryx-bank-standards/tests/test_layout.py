"""The canvas must be easy to follow: left to right, few crossings, nothing overlapping or run through."""
import re

import pytest

import ayx_layout as lay
import ayx_validate
import build_examples
from ayx_build import BuildError, Workflow, cfg
from conftest import make_good


def rules(path, severity="error", **kw):
    return {f.rule for f in ayx_validate.validate(path, **kw) if f.severity == severity}


def move(xml: str, tool_id: int, x: int | None = None, y: int | None = None) -> str:
    """Rewrite the canvas position of one tool."""
    pat = re.compile(rf'(<Node ToolID="{tool_id}">\s*<GuiSettings[^>]*>\s*<Position x=")(\d+)(" y=")(\d+)(")')
    assert pat.search(xml), f"tool {tool_id} not found"
    return pat.sub(lambda m: f"{m.group(1)}{x if x is not None else m.group(2)}{m.group(3)}{y if y is not None else m.group(4)}{m.group(5)}", xml, count=1)


def pos(xml: str, tool_id: int) -> tuple[int, int]:
    m = re.search(rf'<Node ToolID="{tool_id}">\s*<GuiSettings[^>]*>\s*<Position x="(\d+)" y="(\d+)"', xml)
    return int(m.group(1)), int(m.group(2))


def tangled() -> Workflow:
    """Four inputs each feeding four unions: a complete bipartite graph that cannot be drawn without crossings."""
    wf = Workflow("tangle_test_v1", description="d", author="a")
    wf.header(purpose="p", owner="o", inputs="i", outputs="o", schedule="s", controls="c", euc_id="e", change_log=["v1"])
    c1, c2 = wf.container("01 Inputs", "input"), wf.container("03 Business Logic", "logic")
    sources = []
    for i in range(4):
        t = c1.add("text_input", cfg.text_input(["a"], [[str(i)]]), note=f"Input {i}")
        s = c1.add("select", cfg.select([("a", "Int32", 4)]), note=f"Select {i}")
        wf.connect(t, s)
        sources.append(s)
    for i in range(4):
        u = c2.add("union", cfg.union(), note=f"Union {i}")
        for s in sources:
            wf.connect(s, u)
    return wf


# ----------------------------------------------------------------------------- geometry
def test_anchor_order_matches_designer_stacking():
    assert lay.anchor_dy("filter", "True", "out") < lay.anchor_dy("filter", "False", "out")
    assert lay.anchor_dy("join", "Left", "out") < lay.anchor_dy("join", "Join", "out") < lay.anchor_dy("join", "Right", "out")
    assert lay.anchor_dy("append_fields", "Targets", "in") < lay.anchor_dy("append_fields", "Source", "in")
    assert lay.anchor_dy("select", "Output", "out") == 0


def test_crossing_and_through_detection():
    boxes = {k: lay.Box(k, x, y) for k, x, y in [("a", 0, 0), ("b", 0, 120), ("c", 312, 0), ("d", 312, 120), ("m", 156, 0)]}
    straight = [lay.Edge("a", "Output", "c", "Input"), lay.Edge("b", "Output", "d", "Input")]
    crossed = [lay.Edge("a", "Output", "d", "Input"), lay.Edge("b", "Output", "c", "Input")]
    assert lay.crossings(straight, boxes) == [] and len(lay.crossings(crossed, boxes)) == 1
    assert [b.id for _, b in lay.through_tools(straight, boxes)] == ["m"]      # a -> c runs straight through m
    fan = [lay.Edge("a", "Output", "c", "Input"), lay.Edge("a", "Output", "d", "Input")]
    assert lay.crossings(fan, boxes) == []                                      # two lines from one anchor fan out


def test_upper_stream_into_lower_anchor_is_a_crossing():
    boxes = {"t": lay.Box("t", 0, 120, key="summarize"), "s": lay.Box("s", 156, 0, key="summarize"), "a": lay.Box("a", 312, 120, key="append_fields")}
    bad = [lay.Edge("t", "Output", "a", "Targets"), lay.Edge("s", "Output", "a", "Source")]     # stream from above into the lower anchor
    good = [lay.Edge("s", "Output", "a", "Targets"), lay.Edge("t", "Output", "a", "Source")]
    assert len(lay.crossings(bad, boxes)) == 1 and lay.crossings(good, boxes) == []


# ------------------------------------------------------------------------------ builder
def test_builder_lays_out_left_to_right_on_one_grid():
    wf = make_good()
    m = wf.layout_report()
    assert not m["backward"] and not m["overlaps"] and not m["through_tools"] and not m["crossings"]
    main = [n for n in wf.nodes if n.key in ("text_input", "select", "filter", "summarize", "output_data")]
    assert [n.x for n in main] == sorted(n.x for n in main)
    assert len({n.y for n in main}) == 1, "the main line of a simple flow is one straight row"
    assert all((n.x - Workflow.LEFT) % Workflow.COL == 0 for n in main)


def test_controls_sit_in_their_own_lane_under_the_main_flow():
    wf = make_good()
    wf.layout_report()
    by_caption = {c.caption: c for c in wf.containers}
    control, others = by_caption["04 Controls & Recon"], [c for c in wf.containers if c.style != "control"]
    assert all(control.y >= c.y + c.height for c in others)
    for c in wf.containers:
        assert all(c.x <= n.x and n.x + 42 <= c.x + c.width and c.y <= n.y and n.y + 42 <= c.y + c.height for n in c.children)


def test_backward_stage_flow_is_refused():
    wf = make_good()
    out_stage, in_stage = wf.containers[3], wf.containers[0]
    late = out_stage.add("select", cfg.select(["status"]), note="Select: late")
    early = in_stage.add("sort", cfg.sort(["status"]), note="Sort: early")
    wf.connect(wf.nodes[4], late)
    wf.connect(late, early)
    with pytest.raises(BuildError, match="backward line"):
        wf.to_string()


def test_tangled_flow_is_refused_at_save(tmp_path):
    wf = tangled()
    m = wf.layout_report()
    assert len(m["crossings"]) > m["budget"]
    with pytest.raises(BuildError, match="hard to follow"):
        wf.save(tmp_path / "tangle.yxmd")
    p = wf.save(tmp_path / "tangle.yxmd", allow_tangled=True)
    assert "L303" in rules(p)                      # and the validator still calls it out


def test_examples_are_clean():
    for fn in build_examples.EXAMPLES:
        pass                                        # building them at all means save() accepted the layout
    for path in sorted(p for p in build_examples.HERE.rglob("*") if p.suffix.lower() in (".yxmd", ".yxmc", ".yxwz")):
        doc = ayx_validate.Doc(path)
        boxes, edges = ayx_validate.canvas_geometry(doc)
        m = lay.metrics(edges, boxes)
        assert not m["backward"] and not m["overlaps"] and not m["through_tools"], path.name
        assert len(m["crossings"]) <= 1, f"{path.name}: {len(m['crossings'])} crossings"


# ---------------------------------------------------------------------------- validator
def test_backward_connector_is_flagged(good_xml, write):
    x_select, _ = pos(good_xml, 4)
    bad = move(good_xml, 6, x=x_select - 300)       # Filter dragged to the left of the Select that feeds it
    assert "L301" in rules(write(bad))
    assert "L301" in rules(write(bad), "warning", mode="development")


def test_overlapping_tools_are_flagged(good_xml, write):
    x, y = pos(good_xml, 4)
    assert "L302" in rules(write(move(good_xml, 6, x=x + 10, y=y + 10)))


def test_line_through_a_tool_is_flagged(good_xml, write):
    (x6, y6), (x7, _) = pos(good_xml, 6), pos(good_xml, 7)
    bad = move(good_xml, 11, x=(x6 + x7) // 2 - 21, y=y6)     # output tool dropped onto the Filter -> Summarize line
    found = [f for f in ayx_validate.validate(write(bad)) if f.rule == "L304"]
    assert found and "runs through" in found[0].message


def test_crossing_budget(tmp_path):
    p = tangled().save(tmp_path / "t.yxmd", allow_tangled=True)
    msg = next(f.message for f in ayx_validate.validate(p) if f.rule == "L303")
    assert "connectors cross" in msg and "limit 3 for 20 connections" in msg
    import ayx_catalog
    loose = ayx_catalog.load_profile()
    loose["layout"] = {"max_crossings": 500}
    assert "L303" not in {f.rule for f in ayx_validate.validate(p, profile=loose)}


def test_stage_order_is_flagged(good_xml, write):
    bad = good_xml.replace("<Caption>01 Inputs</Caption>", "<Caption>09 Inputs</Caption>")
    assert "L306" in rules(write(bad))


def test_overfull_container_is_flagged(good_xml, write):
    import ayx_catalog
    tight = ayx_catalog.load_profile()
    tight["layout"] = {"max_tools_per_container": 1}
    assert "L307" in {f.rule for f in ayx_validate.validate(write(good_xml), profile=tight)}


def test_structure_only_skips_layout(good_xml, write):
    x_select, _ = pos(good_xml, 4)
    assert rules(write(move(good_xml, 6, x=x_select - 300)), structure_only=True) == set()


def test_renderer_draws_every_tool(tmp_path):
    import ayx_render
    p = make_good().save(tmp_path / "g.yxmd")
    svg, m = ayx_render.render(p)
    assert svg.startswith("<svg") and svg.count("<rect") >= 1 + 4 + 1 + 6      # background, containers, comment, tools
    assert ayx_render.main([str(p)]) == 0 and (tmp_path / "g.canvas.svg").exists()
