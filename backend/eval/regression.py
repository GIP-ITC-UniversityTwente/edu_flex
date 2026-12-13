"""Regression gate: fail when a candidate eval run is worse than the baseline.

Run from backend/ after producing a candidate run with the same cases and courses:
    python -m eval.run_eval --provider hosted --label my-change
    python -m eval.regression eval/results/<candidate>.json

Exit code 0 = pass, 1 = regression, 2 = runs not comparable (different cases,
course snapshot, k or threshold). The baseline defaults to BASELINE below;
update it when a new official baseline is recorded in docs/evaluation.md.

Gates (see docs/evaluation.md, "Regression gate"):
- valid profile rate and violations: fail on a drop / rise larger than
  `max_drop` (absolute, default 0.01), or when the paired bootstrap says "worse".
  The absolute rule is there because a few rare failures (one leaked injection,
  two invalid profiles) are below what the bootstrap can detect.
- hit rate@k: fail only when the paired bootstrap says "worse"; single runs
  vary by about +-0.06, so an absolute threshold would fail on noise.
"""
import argparse
import json
import sys
from pathlib import Path

from eval.compare import CHECK_KEYS
from eval.stats import case_values, paired_bootstrap, verdict

# baseline-v14 (2026-12-13): v13 with the learner text delimited in PROFILE_PROMPT (F9, D35).
# Before: baseline-v13, 20261212-0931-hosted-v13-chain-soft-progref (chain-soft builder, D33:
# prerequisite items no course teaches do not block); baseline-v12,
# 20261211-2232-hosted-v11-catalogue-fit (catalogue fit check, D32); baseline-v11,
# 20261211-2114-hosted-v10-exclusion-rule-rerun (no workplace skills or languages as
# target skills, D31); baseline-v10,
# 20261211-1712-hosted-v10-query-mean (learner's description in the course query,
# COURSE_QUERY=mean, D29); baseline-v9,
# 20261211-1047-hosted-v8-levels-demote (difficulty-aware selection, --levels demote);
# baseline-v8, 20261211-0022-hosted-v7-chain-live
# (prerequisite chaining); baseline-v7, 20261210-2254-hosted-phase2-vector-order;
# baseline-v6, 20261210-1951-hosted-f13-prereq-groups.
BASELINE = Path(__file__).parent / "results" / "20261213-1444-hosted-v13-f9-delimit.json"

# (metric key, label, higher_is_better, absolute tolerance or None for bootstrap only)
GATES = [
    ("valid", "valid profile rate", True, 0.01),
    ("hit_at_k", "hit rate@k", True, None),
    ("violations", "violations", False, 0.01),
]


def check(baseline, candidate, n_boot=10000, seed=0, max_drop=None):
    """Compare two loaded result dicts. Returns (status, rows, problems).

    status: "pass", "fail" or "not comparable". rows: one dict per gate.
    max_drop overrides the absolute tolerance of the gates that have one.
    """
    problems = [f"{k} differs: baseline {baseline['meta'].get(k)}, candidate {candidate['meta'].get(k)}"
                for k in CHECK_KEYS if baseline["meta"].get(k) != candidate["meta"].get(k)]
    if set(baseline["runs"]) != set(candidate["runs"]):
        problems.append("case ids differ")
    if problems:
        return "not comparable", [], problems

    rows, failed = [], False
    for key, label, higher_is_better, tol in GATES:
        if tol is not None and max_drop is not None:
            tol = max_drop
        res = paired_bootstrap(case_values(baseline["runs"], key), case_values(candidate["runs"], key),
                               n_boot=n_boot, seed=seed)
        if res is None:
            rows.append({"metric": label, "result": None, "verdict": "n/a", "ok": True, "reason": ""})
            continue
        v = verdict(res, higher_is_better)
        reasons = []
        if v == "worse":
            reasons.append("bootstrap: worse")
        if tol is not None:
            change = res["diff"] if higher_is_better else -res["diff"]  # negative = got worse
            if change < -tol - 1e-12:
                reasons.append(f"{'dropped' if higher_is_better else 'rose'} by {abs(res['diff']):.3f} (> {tol})")
        ok = not reasons
        failed |= not ok
        rows.append({"metric": label, "result": res, "verdict": v, "ok": ok, "reason": "; ".join(reasons)})
    return ("fail" if failed else "pass"), rows, []


def format_report(status, rows, problems, baseline_id, candidate_id):
    lines = [f"Regression gate: {candidate_id} vs baseline {baseline_id}: {status.upper()}"]
    if problems:
        lines += [f"  - {p}" for p in problems]
        lines.append("  Re-run the candidate with the baseline's cases and course snapshot.")
        return "\n".join(lines)
    lines += ["", "| metric | baseline | candidate | diff | 95% CI | result |", "|---|---|---|---|---|---|"]
    for r in rows:
        res = r["result"]
        if res is None:
            lines.append(f"| {r['metric']} | - | - | - | - | n/a |")
            continue
        outcome = "ok" if r["ok"] else f"FAIL ({r['reason']})"
        lines.append(f"| {r['metric']} | {res['mean_a']:.3f} | {res['mean_b']:.3f} | {res['diff']:+.3f} | "
                     f"[{res['ci_low']:+.3f}, {res['ci_high']:+.3f}] | {outcome} |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("candidate", help="candidate run (.json)")
    parser.add_argument("--baseline", default=str(BASELINE), help="baseline run (.json)")
    parser.add_argument("--max-drop", type=float, default=None,
                        help="absolute tolerance for valid rate and violations (default 0.01)")
    parser.add_argument("--n-boot", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    baseline = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
    candidate = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
    status, rows, problems = check(baseline, candidate, args.n_boot, args.seed, args.max_drop)
    print(format_report(status, rows, problems, baseline["meta"]["run_id"], candidate["meta"]["run_id"]))
    sys.exit({"pass": 0, "fail": 1}.get(status, 2))


if __name__ == "__main__":
    main()
