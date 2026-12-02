"""Each test breaks a known-good workflow in exactly one way and expects exactly that rule to fire."""
import json
import re
from pathlib import Path

import pytest

import ayx_validate
from conftest import make_good

FIXTURES = Path(__file__).parent / "fixtures"


def rules(path, severity=None, **kw):
    return {f.rule for f in ayx_validate.validate(path, **kw) if severity is None or f.severity == severity}


def mutate(text: str, old: str, new: str, count: int = 1) -> str:
    assert old in text, f"fixture drifted: {old!r} not found"
    return text.replace(old, new, count)


def test_good_workflow_has_no_findings(good_xml, write):
    assert ayx_validate.validate(write(good_xml)) == []


def test_not_well_formed(good_xml, write):
    assert rules(write(mutate(good_xml, "</Nodes>", ""))) == {"S001"}
    assert rules(write('<AlteryxDocument yxmdVer="2025.1"><Nodes><Node ToolID="1"><X a="1 < 2"/></Node></Nodes></AlteryxDocument>')) == {"S001"}


def test_wrong_root_and_missing_version(write):
    assert rules(write("<Workflow/>")) == {"S002"}
    assert "S002" in rules(write("<AlteryxDocument><Nodes/><Connections/><Properties/></AlteryxDocument>"))


def test_version_newer_than_target(good_xml, write):
    assert rules(write(mutate(good_xml, 'yxmdVer="2025.1"', 'yxmdVer="2026.4"')), "error") == {"S003"}
    assert rules(write(mutate(good_xml, 'yxmdVer="2025.1"', 'yxmdVer="2024.2"'))) == set()
    assert rules(write(mutate(good_xml, 'yxmdVer="2025.1"', 'yxmdVer="11.0"'))) == set()


def test_duplicate_tool_id(good_xml, write):
    # the Filter (ToolID 6) in one container takes the ID of the Select (4) in another: IDs are document-wide
    bad = mutate(good_xml, '<Node ToolID="6">', '<Node ToolID="4">')
    assert "S005" in rules(write(bad), "error")


def test_dangling_connection(good_xml, write):
    bad = mutate(good_xml, '<Destination ToolID="9" Connection="Input"/>', '<Destination ToolID="999" Connection="Input"/>')
    assert "S006" in rules(write(bad), "error")


def test_wrong_plugin_string(good_xml, write):
    bad = mutate(good_xml, "AlteryxSpatialPluginsGui.Summarize.Summarize", "AlteryxBasePluginsGui.Summarize.Summarize")
    assert rules(write(bad), "error") == {"S007"}
    # the same file under --structure-only is a warning, so third-party files can still be inspected
    assert rules(write(bad), "error", structure_only=True) == set()


@pytest.mark.parametrize("old,new", [
    ('<Origin ToolID="6" Connection="True"/>', '<Origin ToolID="6" Connection="Output"/>'),   # Filter has no Output
    ('<Destination ToolID="7" Connection="Input"/>', '<Destination ToolID="7" Connection="Left"/>'),  # Summarize has no Left
])
def test_bad_anchor(good_xml, write, old, new):
    assert rules(write(mutate(good_xml, old, new)), "error") == {"S008"}


def test_wrong_engine_entry_point(good_xml, write):
    bad = mutate(good_xml, 'EngineDll="AlteryxSpatialPluginsEngine.dll" EngineDllEntryPoint="AlteryxSummarize"',
                 'EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxSummarise"')
    assert rules(write(bad), "error") == {"S011"}


def test_unnamed_test_input(good_xml, write):
    bad = mutate(good_xml, '<Connection name="#1">', "<Connection>")
    assert "S012" in rules(write(bad), "error")


def test_orphan_tool_is_a_warning(good_xml, write):
    bad = mutate(good_xml, '<Connection>\n      <Origin ToolID="7" Connection="Output"/>\n      <Destination ToolID="11" Connection="Input"/>\n    </Connection>', "")
    assert "S009" in rules(write(bad), "warning")


def test_amp_only_tool_without_amp(good_xml, write):
    bad = mutate(good_xml, "AlteryxBasePluginsGui.Test.Test", "AlteryxBasePluginsGui.ExpectEqual.ExpectEqual")
    bad = mutate(bad, 'EngineDllEntryPoint="AlteryxTest"', 'EngineDllEntryPoint="AlteryxExpectEqual"')
    bad = mutate(bad, ' RunE2="T"', "")
    bad = mutate(bad, '<RunWithE2 value="True"/>', '<RunWithE2 value="False"/>')
    assert "S015" in rules(write(bad), "error")


def test_embedded_password(good_xml, write):
    assert rules(write(mutate(good_xml, "<Passwords/>", "<Passwords>00FAKE00NOT0A0REAL0PASSWORD00</Passwords>")), "error") == {"P101"}


def test_connection_string_with_password(good_xml, write):
    bad = mutate(good_xml, ".\\out.csv</File>", "odbc:DSN=PROD;UID=svc;PWD=not-a-real-password|||T</File>")
    assert {"P102", "P105"} <= rules(write(bad), "error")


def test_user_and_absolute_paths(good_xml, write):
    assert rules(write(mutate(good_xml, ".\\out.csv</File>", "C:\\Users\\jdoe\\Desktop\\out.csv</File>")), "error") == {"P103"}
    assert rules(write(mutate(good_xml, ".\\out.csv</File>", "D:\\Data\\out.csv</File>")), "error") == {"P104"}
    assert rules(write(mutate(good_xml, ".\\out.csv</File>", "\\\\fileserver\\shared\\out.csv</File>")), "error") == {"P104"}
    assert rules(write(mutate(good_xml, ".\\out.csv</File>", "%Engine.WorkflowDirectory%out.csv</File>"))) == set()


def test_prohibited_and_approval_tools(good_xml, write):
    run_cmd = mutate(good_xml, "AlteryxBasePluginsGui.Test.Test", "AlteryxBasePluginsGui.RunCommand.RunCommand")
    run_cmd = mutate(run_cmd, 'EngineDllEntryPoint="AlteryxTest"', 'EngineDllEntryPoint="AlteryxRunCommand"')
    assert "P106" in rules(write(run_cmd), "error")
    py = mutate(good_xml, "AlteryxBasePluginsGui.Test.Test", "JupyterCode")
    py = mutate(py, 'EngineDll="AlteryxBasePluginsEngine.dll" EngineDllEntryPoint="AlteryxTest"', 'EngineDll="AlteryxJupyterPluginEngine.dll" EngineDllEntryPoint="AlteryxJupyter"')
    assert "P107" in rules(write(py), "error")
    assert "P107" in rules(write(py), "warning", mode="development")


def test_browse_in_production(good_xml, write):
    bad = mutate(good_xml, "AlteryxBasePluginsGui.Test.Test", "AlteryxBasePluginsGui.BrowseV2.BrowseV2")
    bad = mutate(bad, 'EngineDllEntryPoint="AlteryxTest"', 'EngineDllEntryPoint="AlteryxBrowseV2"')
    bad = mutate(bad, '<DisableBrowse value="True"/>', '<DisableBrowse value="False"/>')
    assert "P108" in rules(write(bad), "error")


def test_missing_annotation(good_xml, write):
    bad = mutate(good_xml, "<AnnotationText>Filter: active</AnnotationText>", "")
    assert rules(write(bad), "error") == {"P109"}
    assert rules(write(bad), "error", mode="development") == set()


def test_missing_header_and_incomplete_header(good_xml, write):
    assert rules(write(mutate(good_xml, "PURPOSE: p", "NOTES: p")), "error") == {"P110"}
    assert rules(write(mutate(good_xml, "EUC/MRM ID: e", "")), "error") == {"P110"}


def test_missing_controls(good_xml, write):
    assert rules(write(mutate(good_xml, "<Caption>04 Controls &amp; Recon</Caption>", "<Caption>04 Checks</Caption>")), "error") == {"P111"}
    no_test = mutate(good_xml, "AlteryxBasePluginsGui.Test.Test", "AlteryxBasePluginsGui.Sort.Sort")
    no_test = mutate(no_test, 'EngineDllEntryPoint="AlteryxTest"', 'EngineDllEntryPoint="AlteryxSort"')
    assert "P111" in rules(write(no_test), "error")


def test_cancel_on_error_and_meta_info(good_xml, write):
    assert rules(write(mutate(good_xml, '<CancelOnError value="True"/>', '<CancelOnError value="False"/>')), "error") == {"P113"}
    assert rules(write(mutate(good_xml, "<Author>tests</Author>", "<Author/>")), "error") == {"P115"}
    assert rules(write(mutate(good_xml, "<LayoutType>Horizontal</LayoutType>", "<LayoutType>Vertical</LayoutType>")), "warning") == {"P114"}


def test_design_warnings(good_xml, write):
    unknown = mutate(good_xml, '<SelectField field="*Unknown" selected="False"/>', '<SelectField field="*Unknown" selected="True"/>')
    assert rules(write(unknown), "warning") == {"P117"}
    huge = mutate(good_xml, 'type="V_String" size="20"', 'type="V_WString" size="1073741823"')
    assert rules(write(huge), "warning") == {"P118"}
    dated = mutate(good_xml, "[bal_usd] &lt; 1000", '[d] &gt; "2026-01-31"')
    assert rules(write(dated), "warning") == {"P124"}
    # input wired straight past the Select
    bypass = mutate(good_xml, '<Origin ToolID="4" Connection="Output"/>\n      <Destination ToolID="6" Connection="Input"/>',
                    '<Origin ToolID="3" Connection="Output"/>\n      <Destination ToolID="6" Connection="Input"/>')
    assert "P116" in rules(write(bypass), "warning")


def test_node_inside_a_configuration_is_not_a_tool(good_xml, write):
    """Regression: a real file embeds <Node> elements inside tool data. They are not workflow tools."""
    embedded = mutate(good_xml, "<c>A1</c>", "<c>A1</c><Node><Nested/></Node>")
    assert rules(write(embedded), "error") == set()


def test_macro_anchor_names_are_checked_against_the_macro(tmp_path):
    import build_examples
    build_examples.example_d(tmp_path)
    caller = tmp_path / "d_batch_macro" / "alm_mtd_accrual_by_asof_build_v1.yxmd"
    assert ayx_validate.validate(caller) == []
    text = caller.read_text(encoding="utf-8")
    caller.write_text(text.replace('Connection="Balances"', 'Connection="Input5"'), encoding="utf-8")
    assert rules(caller, "error") == {"S017"}


def test_stale_action_destination(tmp_path):
    import build_examples
    build_examples.example_d(tmp_path)
    macro = tmp_path / "d_batch_macro" / "calc_mtd_accrual_batch_v1.yxmc"
    assert ayx_validate.validate(macro) == []
    text = macro.read_text(encoding="utf-8")
    macro.write_text(re.sub(r"<Destination>\d+/Expression</Destination>", "<Destination>777/Expression</Destination>", text), encoding="utf-8")
    assert rules(macro, "error") == {"S016"}


def test_approved_connection_list(tmp_path):
    import ayx_catalog
    import build_examples
    build_examples.example_c(tmp_path)
    wf = next((tmp_path / "c_snowflake_rollforward").glob("*.yxmd"))
    profile = ayx_catalog.load_profile()
    profile["approved_indb_connections"] = ["SNOWFLAKE_ANALYTICS_PROD"]
    assert {f.rule for f in ayx_validate.validate(wf, profile=profile) if f.severity == "error"} == {"P105"}
    profile["approved_indb_connections"] = ["SNOWFLAKE_ANALYTICS_DEV"]
    assert ayx_validate.validate(wf, profile=profile) == []


@pytest.mark.parametrize("name,rule", [("bad_anchor.yxmd", "S008"), ("duplicate_id.yxmd", "S005"), ("embedded_password.yxmd", "P101")])
def test_committed_negative_fixtures(name, rule):
    assert rule in rules(FIXTURES / name, "error")


def test_cli_exit_codes_and_json(good_xml, write, capsys, tmp_path):
    good = write(good_xml, "good.yxmd")
    bad = write(mutate(good_xml, "<Passwords/>", "<Passwords>ABC123</Passwords>"), "bad.yxmd")
    assert ayx_validate.main([str(good)]) == 0
    assert ayx_validate.main([str(bad)]) == 1
    assert ayx_validate.main([str(tmp_path / "missing.yxmd")]) == 2
    capsys.readouterr()
    assert ayx_validate.main(["--json", str(good), str(bad)]) == 1
    report = json.loads(capsys.readouterr().out)
    assert [r["passed"] for r in report["results"]] == [True, False]
    assert report["results"][1]["findings"][0]["rule"] == "P101"
    warn_only = write(mutate(good_xml, "<LayoutType>Horizontal</LayoutType>", "<LayoutType>Vertical</LayoutType>"), "warn.yxmd")
    assert ayx_validate.main([str(warn_only)]) == 0
    assert ayx_validate.main(["--strict", str(warn_only)]) == 1


def test_message_must_not_log_personal_identifiers(tmp_path):
    from ayx_build import cfg
    wf = make_good()
    msg = wf.containers[2].add("message", cfg.message('"Break for " + [customer_name] + " / " + [acct_number]', condition="[sum_bal_usd] < 0"), note="Message: break")
    wf.connect(wf.nodes[4], msg)
    p = wf.save(tmp_path / "pii.yxmd")
    found = [f for f in ayx_validate.validate(p) if f.rule == "P125"]
    assert found and "[acct_number]" in found[0].message and "[customer_name]" in found[0].message
    assert rules(p, "warning", mode="development") >= {"P125"}
    safe = make_good()
    ok = safe.containers[2].add("message", cfg.message('"Break in segment " + [status] + ": " + ToString([sum_bal_usd], 2)', condition="[sum_bal_usd] < 0"), note="Message: break")
    safe.connect(safe.nodes[4], ok)
    assert "P125" not in rules(safe.save(tmp_path / "ok.yxmd"))
