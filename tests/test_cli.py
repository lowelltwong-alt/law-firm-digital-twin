from __future__ import annotations

import json

from law_firm_digital_twin import cli


def _run(monkeypatch, capsys, *argv: str) -> str:
    monkeypatch.setattr("sys.argv", ["law-firm-digital-twin", *argv])
    cli.main()
    return capsys.readouterr().out


def test_default_output_is_the_json_evaluator_export(monkeypatch, capsys) -> None:
    export = json.loads(_run(monkeypatch, capsys))
    assert len(export["runs"]) == 8
    assert export["synthetic_non_predictive"] is True


def test_summary_reports_every_run_and_the_bundle_hash(monkeypatch, capsys) -> None:
    export = json.loads(_run(monkeypatch, capsys))
    summary = _run(monkeypatch, capsys, "--summary")
    assert export["bundle_hash"] in summary
    assert "8 matters simulated, all closed, audited, and reconciled." in summary
    assert "Synthetic and non-predictive" in summary
    for run in export["runs"]:
        assert run["route"] in summary


def test_summary_is_deterministic_per_seed(monkeypatch, capsys) -> None:
    first = _run(monkeypatch, capsys, "--seed", "beta", "--summary")
    second = _run(monkeypatch, capsys, "--seed", "beta", "--summary")
    other = _run(monkeypatch, capsys, "--seed", "gamma", "--summary")
    assert first == second
    assert first != other


def test_summary_flags_failures_instead_of_hiding_them() -> None:
    result = {
        "simulator": "Law Firm Digital Twin",
        "scope": "test",
        "bundle_hash": "0" * 64,
        "runs": [
            {
                "route": "early_settlement",
                "blind_label": "arm_a",
                "resolution_outcome": "defense_favorable",
                "closed": True,
                "audit_passed": False,
                "finance_errors": ["unbalanced"],
            }
        ],
        "treatment_blind_comparisons": [],
    }
    summary = cli.format_summary(result, "alpha")
    assert "FAIL" in summary
    assert "ERRORS" in summary
    assert "WITH FAILURES" in summary
