"""The committed examples must validate cleanly and match what the builder produces today."""
import csv
from pathlib import Path

import pytest

import ayx_validate
import build_examples

EXAMPLES = Path(build_examples.__file__).parent
FILES = sorted(p for p in EXAMPLES.rglob("*") if p.suffix.lower() in (".yxmd", ".yxmc", ".yxwz"))


def test_all_examples_are_present():
    assert [p.suffix for p in FILES].count(".yxmd") == 4 and len(FILES) == 6
    for d in ("a_control_totals", "b_gl_subledger_recon", "c_snowflake_rollforward", "d_batch_macro", "e_analytic_app"):
        assert (EXAMPLES / d / "README.md").exists(), d
        assert list((EXAMPLES / d).glob("expected_*.csv")), d


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_example_passes_production_validation_with_no_warnings(path):
    assert ayx_validate.validate(path) == []


def test_examples_are_reproducible(tmp_path):
    for built in build_examples.build_all(tmp_path):
        committed = EXAMPLES / built.relative_to(tmp_path)
        assert built.read_bytes() == committed.read_bytes(), f"{committed.name} is stale: rerun build_examples.py"
    for exp in tmp_path.rglob("expected_*.csv"):
        assert exp.read_bytes() == (EXAMPLES / exp.relative_to(tmp_path)).read_bytes()


def test_expected_control_totals_reconcile():
    row = next(csv.DictReader((EXAMPLES / "a_control_totals" / "expected_control_totals.csv").open()))
    assert int(row["in_count"]) == int(row["active_count"]) + int(row["excluded_count"])
    assert row["var_bal_usd"] == "0.00" and row["control_status"] == "PASS"
    roll = list(csv.DictReader((EXAMPLES / "c_snowflake_rollforward" / "expected_deposit_rollforward.csv").open()))
    assert {r["SEGMENT"] for r in roll} == {"Commercial", "Private", "Retail"} and all(r["VARIANCE_USD"] == "0.00" for r in roll)


def test_examples_contain_no_secrets_or_real_paths():
    for p in FILES:
        text = p.read_text(encoding="utf-8")
        assert "PWD=" not in text.upper() and "C:\\" not in text and "<Passwords>" not in text
