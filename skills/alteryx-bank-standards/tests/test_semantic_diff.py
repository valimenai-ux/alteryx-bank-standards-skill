import re

import ayx_semantic_diff as sd
from conftest import make_good


def test_layout_and_metadata_changes_are_ignored(good_xml, write):
    a = write(good_xml, "a.yxmd")
    moved = re.sub(r'<Position x="(\d+)" y="(\d+)"', lambda m: f'<Position x="{int(m.group(1)) + 500}" y="{int(m.group(2)) + 7}"', good_xml)
    moved = moved.replace('<ZoomLevel value="0"/>', '<ZoomLevel value="3"/>')
    moved = moved.replace("</Annotation>\n          </Properties>\n          <EngineSettings EngineDll=\"AlteryxBasePluginsEngine.dll\" EngineDllEntryPoint=\"AlteryxSelect\"/>",
                          "</Annotation>\n            <MetaInfo connection=\"Output\"><RecordInfo><Field name=\"acct_id\" type=\"V_String\" size=\"20\"/></RecordInfo></MetaInfo>\n          </Properties>\n          <EngineSettings EngineDll=\"AlteryxBasePluginsEngine.dll\" EngineDllEntryPoint=\"AlteryxSelect\"/>")
    assert "RecordInfo" in moved
    b = write(moved, "b.yxmd")
    assert sd.is_empty(sd.diff(sd.model(a), sd.model(b)))
    assert sd.main([str(a), str(b)]) == 0
    assert sd.textconv(a) == sd.textconv(b)


def test_configuration_change_is_reported(good_xml, write, capsys):
    a = write(good_xml, "a.yxmd")
    b = write(good_xml.replace("[bal_usd] &lt; 1000", "[bal_usd] &lt; 5000"), "b.yxmd")
    d = sd.diff(sd.model(a), sd.model(b))
    assert [t["tool_id"] for t in d["tools_changed"]] == ["6"]
    change = d["tools_changed"][0]["changes"][0]
    assert change["field"] == "configuration" and "1000" in change["old"][0] and "5000" in change["new"][0]
    assert sd.main([str(a), str(b)]) == 1
    assert "~ tool 6" in capsys.readouterr().out


def test_added_tool_connection_and_property(write):
    a = write(make_good().to_string(), "a.yxmd")
    wf = make_good()
    from ayx_build import cfg
    extra = wf.containers[1].add("sort", cfg.sort(["status"]), note="Sort: status")
    wf.connect(wf.nodes[4], extra)
    text = wf.to_string().replace('<CancelOnError value="True"/>', '<CancelOnError value="False"/>')
    b = write(text, "b.yxmd")
    d = sd.diff(sd.model(a), sd.model(b))
    assert [t["tool_id"] for t in d["tools_added"]] == [str(extra.tool_id)]
    assert d["connections_added"] == [f"7:Output -> {extra.tool_id}:Input"]
    assert [p["property"] for p in d["properties_changed"]] == ["CancelOnError"]
    assert not d["tools_removed"] and not d["connections_removed"]


def test_annotation_and_rewire_are_reported(good_xml, write):
    a = write(good_xml, "a.yxmd")
    b = write(good_xml.replace("Filter: active", "Filter: active only").replace('<Origin ToolID="6" Connection="True"/>', '<Origin ToolID="6" Connection="False"/>'), "b.yxmd")
    d = sd.diff(sd.model(a), sd.model(b))
    assert d["tools_changed"][0]["changes"][0]["field"] == "annotation"
    assert d["connections_added"] == ["6:False -> 7:Input"] and d["connections_removed"] == ["6:True -> 7:Input"]


def test_unparseable_file_returns_2(good_xml, write):
    assert sd.main([str(write(good_xml, "a.yxmd")), str(write("<broken", "b.yxmd"))]) == 2
