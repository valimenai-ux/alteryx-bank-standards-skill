import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(SKILL / "references" / "examples"))

from ayx_build import Workflow, cfg  # noqa: E402


def make_good(profile: str = "production", amp: bool = True) -> Workflow:
    """A small workflow that satisfies every production rule."""
    wf = Workflow("test_good_build_v1", description="Test workflow", author="tests", profile=profile, amp=amp)
    wf.header(purpose="p", owner="o", inputs="i", outputs="o", schedule="s", controls="c", euc_id="e", change_log=["v1"])
    c1 = wf.container("01 Inputs", "input")
    src = c1.add("text_input", cfg.text_input(["acct_id", "status", "bal_usd"], [["A1", "ACTIVE", "10.00"], ["A2", "CLOSED", "5.00"]]), note="Input: sample")
    sel = c1.add("select", cfg.select([("acct_id", "V_String", 20), ("status", "V_String", 10), ("bal_usd", "FixedDecimal", "19.2")]), note="Select: types")
    c3 = wf.container("03 Business Logic", "logic")
    flt = c3.add("filter", cfg.filter('[status] = "ACTIVE" AND [bal_usd] < 1000'), note="Filter: active")
    summ = c3.add("summarize", cfg.summarize([("status", "GroupBy", "status"), ("bal_usd", "Sum", "sum_bal_usd")]), note="Summarize: by status")
    c4 = wf.container("04 Controls & Recon", "control")
    test = c4.add("test", cfg.test([("Has rows", 1, "ExpAll", "[sum_bal_usd] >= 0")]), note="Test: sanity")
    c5 = wf.container("05 Outputs", "output")
    out = c5.add("output_data", cfg.output_file(r".\out.csv"), note="Output: csv")
    wf.connect(src, sel)
    wf.connect(sel, flt)
    wf.connect(flt, summ, "True")
    wf.connect(summ, test)
    wf.connect(summ, out)
    return wf


@pytest.fixture
def good_xml() -> str:
    return make_good().to_string()


@pytest.fixture
def write(tmp_path):
    def _write(text: str, name: str = "wf.yxmd") -> Path:
        p = tmp_path / name
        p.write_text(text, encoding="utf-8")
        return p
    return _write
