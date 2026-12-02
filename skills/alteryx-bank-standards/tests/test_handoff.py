"""The handoff must stay true: every file it names exists, and every script and reference is named in it."""
import re
from pathlib import Path

import ayx_harvest
import build_examples

SKILL = Path(__file__).resolve().parent.parent
ROOT = SKILL.parent.parent
HANDOFF = (SKILL / "HANDOFF.md").read_text(encoding="utf-8")


def test_handoff_names_every_script_and_reference():
    for p in sorted((SKILL / "scripts").iterdir()):
        if p.is_file() and not p.name.startswith("."):
            assert p.name in HANDOFF, f"scripts/{p.name} is not described in HANDOFF.md"
    for p in sorted((SKILL / "references").glob("*.md")):
        assert p.name in HANDOFF, f"references/{p.name} is not described in HANDOFF.md"


def test_every_path_the_handoff_mentions_exists():
    for rel in set(re.findall(r"`((?:references|scripts|tests)/[A-Za-z0-9_./-]+)`", HANDOFF)):
        assert (SKILL / rel).exists(), f"HANDOFF.md mentions {rel}, which does not exist"
    for name in ("README.md", "AGENTS.md", "GOLDEN_TEMPLATE_REQUEST.md", "PLAN.md", "NOTICE", "LICENSE"):
        assert name in HANDOFF and (ROOT / name).exists(), name


def test_agents_file_points_at_the_handoff():
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "skills/alteryx-bank-standards/HANDOFF.md" in agents and "SKILL.md" in agents


def test_skill_name_matches_its_folder():
    front = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
    assert f"name: {SKILL.name}" in front


def test_harvest_agrees_with_the_catalog_on_our_own_examples():
    found = ayx_harvest.harvest(build_examples.HERE)
    assert found["files"] == 6 and found["unreadable"] == 0
    assert ayx_harvest.differences(found) == []
    assert set(found["plugins"]["AlteryxBasePluginsGui.Filter.Filter"]["outputs"]) == {"True", "False"}
    assert "macro:calc_mtd_accrual_batch_v1.yxmc" in found["plugins"]


def test_harvest_redacts_credentials_and_paths():
    text = ayx_harvest.redact("<File>odbc:DSN=PROD;UID=svc;PWD=abc123|||T</File><Passwords>ZZZ</Passwords><X>C:\\Users\\someone\\f.csv</X> c.cid.123b5925-e1e5-4568")
    assert "abc123" not in text and "svc" not in text and "ZZZ" not in text and "someone" not in text and "123b5925" not in text
    found = ayx_harvest.harvest(SKILL / "tests" / "fixtures")
    samples = " ".join(found["plugins"]["AlteryxBasePluginsGui.DbFileOutput.DbFileOutput"]["samples"].values())
    assert "FAKE" not in samples and "<REDACTED>" in samples


def test_harvest_flags_what_the_catalog_does_not_know(tmp_path):
    good = (SKILL / "tests" / "fixtures" / "bad_anchor.yxmd").read_text(encoding="utf-8")
    (tmp_path / "x.yxmd").write_text(good.replace("AlteryxBasePluginsGui.Sort.Sort", "X").replace("AlteryxBasePluginsGui.Test.Test", "Vendor.NewTool.NewTool"), encoding="utf-8")
    diff = ayx_harvest.differences(ayx_harvest.harvest(tmp_path))
    assert any(d.startswith("NEW PLUGIN") and "Vendor.NewTool.NewTool" in d for d in diff)
    assert any(d.startswith("NEW ANCHOR") and "Filter" in d and "Output" in d for d in diff)
