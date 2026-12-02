import pytest
from lxml import etree

import ayx_validate
from ayx_build import BuildError, Workflow, cfg
from conftest import make_good


def errors(path, **kw):
    return [f for f in ayx_validate.validate(path, **kw) if f.severity == "error"]


def test_good_workflow_passes_production_validation(tmp_path):
    p = make_good().save(tmp_path / "good.yxmd")
    assert ayx_validate.validate(p) == []


def test_tool_ids_are_unique_and_children_sit_in_containers(good_xml):
    root = etree.fromstring(good_xml.split("\n", 1)[1])
    ids = [n.get("ToolID") for n in root.iter("Node")]
    assert len(ids) == len(set(ids))
    assert len(root.findall("Nodes/Node/ChildNodes/Node")) == 6
    assert root.get("RunE2") == "T" and root.findtext("Properties/LayoutType") == "Horizontal"


def test_expressions_are_escaped_and_round_trip(good_xml):
    assert "&lt; 1000" in good_xml and '[status] = "ACTIVE"' in good_xml
    root = etree.fromstring(good_xml.split("\n", 1)[1])
    assert root.find(".//Expression").text == '[status] = "ACTIVE" AND [bal_usd] < 1000'
    wf = make_good()
    f = wf.containers[1].add("formula", cfg.formula([("x", 'IF [a] < 1 AND [b] = "q&a"\nTHEN 1 ELSE 0 ENDIF', "Int32", 4)]), note="n")
    wf.connect(wf.nodes[2], f)
    text = wf.to_string()
    assert "&lt; 1 AND [b] = &quot;q&amp;a&quot;&#10;THEN" in text
    assert etree.fromstring(text.split("\n", 1)[1]).find(".//FormulaField[@field='x']").get("expression").count("\n") == 1


def test_no_cached_metadata_is_emitted(good_xml):
    assert "RecordInfo" not in good_xml and "<MetaInfo connection" not in good_xml


def test_unknown_anchor_is_refused():
    wf = make_good()
    flt, summ = wf.nodes[3], wf.nodes[4]
    with pytest.raises(BuildError, match="not a verified output anchor"):
        wf.connect(flt, summ, "Output")
    with pytest.raises(BuildError, match="name one explicitly"):
        wf.connect(flt, summ)


def test_unverified_and_restricted_tools_are_refused():
    wf = make_good()
    with pytest.raises(BuildError, match="UNVERIFIED"):
        wf.add("rank", note="x")
    with pytest.raises(BuildError, match="prohibited"):
        wf.add("run_command", note="x")
    with pytest.raises(BuildError, match="approval"):
        wf.add("python", note="x")
    with pytest.raises(BuildError, match="production"):
        wf.add("browse", note="x")
    with pytest.raises(KeyError, match="Never invent"):
        wf.add("made_up_tool", note="x")


def test_unverified_option_values_are_refused():
    with pytest.raises(BuildError, match="not a verified value"):
        cfg.write_indb("T", "Append")
    assert cfg.write_indb("T", "Append", force=True).findtext("CreateMode") == "Append"
    with pytest.raises(BuildError):
        cfg.join_indb(["a"], ["a"], "LEFT")
    with pytest.raises(BuildError):
        cfg.test([("t", 1, "RecCountMatch", "0")])


def test_secrets_and_absolute_paths_are_refused():
    for bad in (r"C:\Users\someone\data.csv", r"\\server\share\x.csv", "odbc:DSN=prod;UID=a;PWD=b", "/Users/x/data.csv"):
        with pytest.raises(BuildError):
            cfg.input_file(bad)
        with pytest.raises(BuildError):
            cfg.output_file(bad)
    with pytest.raises(BuildError, match="NAME of a saved"):
        cfg.connect_indb("odbc:DSN=Snow;PWD=x", "select 1")
    wf = make_good()
    with pytest.raises(BuildError, match="credentials"):
        wf.constant("conn", "DSN=prod;PWD=not-a-real-password")


def test_every_tool_needs_an_annotation():
    wf = make_good()
    with pytest.raises(BuildError, match="annotation"):
        wf.add("sort", cfg.sort(["acct_id"]))


def test_union_inputs_are_named_and_output_order_follows(tmp_path):
    wf = make_good()
    sel, flt = wf.nodes[2], wf.nodes[3]
    u = wf.containers[1].add("union", cfg.union(), note="Union")
    wf.connect(flt, u, "True")
    wf.connect(flt, u, "False")
    root = etree.fromstring(wf.to_string().split("\n", 1)[1])
    named = [c.get("name") for c in root.iterfind("Connections/Connection") if c.find("Destination").get("ToolID") == str(u.tool_id)]
    assert named == ["#1", "#2"]
    assert [e.text for e in root.iterfind(".//OutputOrder/Connection")] == ["#1", "#2"]


def test_test_tool_must_cover_every_input():
    wf = make_good()
    wf.connect(wf.nodes[2], wf.nodes[5])  # second input into the Test tool, no test defined for it
    with pytest.raises(BuildError, match="every input needs a test"):
        wf.to_string()


def test_amp_only_tools_need_amp():
    wf = make_good(amp=False)
    with pytest.raises(BuildError, match="AMP only"):
        wf.add("expect_equal", note="x")
    with pytest.raises(BuildError, match="AMP only"):
        wf.container("cc", control=True)


def test_indb_tools_cannot_enter_a_control_container():
    wf = make_good()
    cc = wf.container("Sequenced step", control=True)
    with pytest.raises(BuildError, match="Control Container"):
        cc.add("connect_indb", cfg.connect_indb("SNOWFLAKE_ANALYTICS_DEV", 'SELECT "A" FROM "T"'), note="x")


def test_file_extension_must_match_kind(tmp_path):
    with pytest.raises(BuildError, match=".yxmd"):
        make_good().save(tmp_path / "x.yxmc")


def test_header_is_mandatory():
    wf = Workflow("x", description="d", author="a")
    wf.add("text_input", cfg.text_input(["a"], [["1"]]), note="n")
    with pytest.raises(BuildError, match="header"):
        wf.to_string()


def test_action_must_hit_real_text():
    m = Workflow("m", kind="macro", description="d", author="a")
    cp = m.question("control_param", None, "date")
    f = m.add("filter", cfg.filter('[d] = "1900-01-01"'), note="n")
    with pytest.raises(BuildError, match="would do nothing"):
        m.action(cp, f, "Expression", "2000-01-01")
    m.action(cp, f, "Expression", "1900-01-01")
    assert cp.annotation_name == f"Control Parameter ({cp.tool_id})"


def test_interface_tools_are_refused_in_plain_workflows():
    with pytest.raises(BuildError, match="macro or an analytic app"):
        make_good().question("date", "d", "d")


def test_development_profile_relaxes_run_settings(tmp_path):
    root = etree.fromstring(make_good(profile="development").to_string().split("\n", 1)[1])
    assert root.find("Properties/CancelOnError").get("value") == "False"
    assert root.find("Properties/DisableBrowse").get("value") == "False"
