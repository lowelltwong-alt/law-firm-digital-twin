from __future__ import annotations

import argparse
import json

from .hashio import canonicalize
from .simulation import run_all_routes


def format_summary(result: dict[str, object], seed: str) -> str:
    """Render the evaluator export as a short plain-text report."""
    runs = result["runs"]
    comparisons = result["treatment_blind_comparisons"]
    lines = [
        f"{result['simulator']} | {result['scope']} | seed={seed}",
        "Synthetic and non-predictive. Arms are blinded: which arm is the",
        "traditional firm and which is the AI-first firm is withheld.",
        "",
        f"{'route':<20}{'arm':<8}{'outcome':<20}{'closed':<8}{'audit':<7}books",
    ]
    for run in runs:
        lines.append(
            f"{run['route']:<20}{run['blind_label']:<8}"
            f"{run['resolution_outcome']:<20}"
            f"{'yes' if run['closed'] else 'no':<8}"
            f"{'pass' if run['audit_passed'] else 'FAIL':<7}"
            f"{'reconciled' if not run['finance_errors'] else 'ERRORS'}"
        )
    lines += ["", "Paired comparison per route (arm mapping withheld):"]
    for comparison in comparisons:
        metrics = comparison["paired_unordered_metrics"]
        values = " vs ".join(metrics["work_value_multiset"])
        lines.append(
            f"  {comparison['route']:<20}work value {values}"
            f"  (difference {metrics['absolute_work_value_difference']})"
        )
    all_ok = all(
        run["closed"] and run["audit_passed"] and not run["finance_errors"]
        for run in runs
    )
    lines += [
        "",
        f"{len(runs)} matters simulated, "
        f"{'all closed, audited, and reconciled' if all_ok else 'WITH FAILURES'}.",
        f"bundle hash: {result['bundle_hash']}",
        "Same seed, same hash: rerun to verify the simulation is deterministic.",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Law Firm Digital Twin walking skeleton.")
    parser.add_argument("--seed", default="alpha", help="deterministic synthetic-world seed")
    parser.add_argument(
        "--summary",
        action="store_true",
        help="print a short plain-text report instead of the full JSON export",
    )
    args = parser.parse_args()
    result = canonicalize(run_all_routes(args.seed))
    if args.summary:
        print(format_summary(result, args.seed))
    else:
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
