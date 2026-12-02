from pathlib import Path

import ayx_catalog

SKILL = Path(__file__).resolve().parent.parent


def test_markdown_is_in_sync_with_json():
    assert (SKILL / "references" / "tool-catalog.md").read_text(encoding="utf-8") == ayx_catalog.render_markdown()


def test_summarize_lives_in_the_spatial_plugin():
    t = ayx_catalog.tool("summarize")
    assert t["plugin"] == "AlteryxSpatialPluginsGui.Summarize.Summarize"
    assert t["engine_dll"] == "AlteryxSpatialPluginsEngine.dll"
    assert "AlteryxBasePluginsGui.Summarize.Summarize" not in ayx_catalog.by_plugin()


def test_anchor_names_that_llms_get_wrong():
    assert ayx_catalog.tool("filter")["outputs"] == ["False", "True"]
    assert ayx_catalog.tool("unique")["outputs"] == ["Duplicates", "Unique"]
    assert ayx_catalog.tool("join")["inputs"] == ["Left", "Right"]
    assert ayx_catalog.tool("join")["outputs"] == ["Join", "Left", "Right"]
    assert ayx_catalog.tool("append_fields")["inputs"] == ["Source", "Targets"]
    assert ayx_catalog.tool("join_indb")["outputs"] == ["Output"]
    assert ayx_catalog.tool("expect_equal")["inputs"] == ["Actual", "Expected"]


def test_every_generatable_tool_has_evidence():
    for key, t in ayx_catalog.load()["tools"].items():
        if t["status"] in ("real-file", "partial"):
            assert t["evidence"]["real_files"] > 0, key
            assert t["plugin"], key
            assert t["gui_only"] or t["entry_point"], key


def test_unverified_tools_carry_no_template():
    rank = ayx_catalog.tool("rank")
    assert rank["status"] == "unverified" and rank["plugin"] is None and rank["config_template"] is None


def test_version_parsing_orders_old_and_new_schemes():
    pv = ayx_catalog.parse_version
    assert pv("11.0") < pv("2019.4") < pv("2025.1") < pv("2025.2") < pv("2026.4")
    assert pv("garbage") == ()
