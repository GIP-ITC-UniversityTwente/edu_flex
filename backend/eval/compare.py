"""Compare two eval runs with a paired bootstrap confidence interval.

Run from backend/:
    python -m eval.compare eval/results/<A>.json eval/results/<B>.json

A is the reference (e.g. the baseline), B the candidate. For every metric it
prints mean(A), mean(B), the difference B - A with a 95% confidence interval,
and a verdict. "no detectable change" means the interval contains 0: the
difference cannot be told apart from noise with this many cases and repeats.
The report is also written to eval/results/compare-<A>-vs-<B>.md.
"""
import argparse
import json
from pathlib import Path

from eval.stats import METRICS, case_values, paired_bootstrap, verdict

CHECK_KEYS = ("suite", "cases_sha", "courses_sha", "k", "skill_match_threshold")


def fmt(v, signed=False):
    if v is None:
        return "-"
    return f"{v:+.3f}" if signed else f"{v:.3f}"


def compare(path_a, path_b, n_boot=10000, seed=0):
    a = json.loads(Path(path_a).read_text(encoding="utf-8"))
    b = json.loads(Path(path_b).read_text(encoding="utf-8"))
    meta_a, meta_b = a["meta"], b["meta"]

    warnings = [f"`{k}` differs: {meta_a.get(k)} vs {meta_b.get(k)}"
                for k in CHECK_KEYS if meta_a.get(k) != meta_b.get(k)]
    common = sorted(set(a["runs"]) & set(b["runs"]))
    if len(common) < max(len(a["runs"]), len(b["runs"])):
        warnings.append(f"only the {len(common)} cases present in both runs are compared")
    runs_a = {c: a["runs"][c] for c in common}
    runs_b = {c: b["runs"][c] for c in common}

    lines = [f"# Compare {meta_a['run_id']} (A) vs {meta_b['run_id']} (B)", "",
             "| | A | B |", "|---|---|---|"]
    for k in ("suite", "provider", "model", "repeats", "cases", "git", "cases_sha", "courses_sha"):
        lines.append(f"| {k} | {meta_a.get(k)} | {meta_b.get(k)} |")
    if warnings:
        lines += ["", "**Warnings:** " + "; ".join(warnings) + ". Differences may come from the "
                  "data, not from the change under test."]
    lines += ["", f"Paired two-level bootstrap over cases and repeats, {n_boot} samples, "
              "95% interval for B - A. Each case weighs the same.", "",
              "| metric | A | B | B - A | 95% CI | verdict |", "|---|---|---|---|---|---|"]

    # A result may carry its own metric list (e.g. the skill-suggestion eval); default: main eval.
    metrics = meta_a.get("metrics") or METRICS
    for key, label, higher_is_better in metrics:
        res = paired_bootstrap(case_values(runs_a, key), case_values(runs_b, key),
                               n_boot=n_boot, seed=seed)
        if res is None:
            lines.append(f"| {label} | - | - | - | - | n/a |")
            continue
        lines.append(f"| {label} | {fmt(res['mean_a'])} | {fmt(res['mean_b'])} | "
                     f"{fmt(res['diff'], True)} | [{fmt(res['ci_low'], True)}, {fmt(res['ci_high'], True)}] | "
                     f"{verdict(res, higher_is_better)} |")
    return "\n".join(lines) + "\n", meta_a["run_id"], meta_b["run_id"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("a", help="reference run (.json)")
    parser.add_argument("b", help="candidate run (.json)")
    parser.add_argument("--n-boot", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    report, id_a, id_b = compare(args.a, args.b, args.n_boot, args.seed)
    out = Path(args.b).parent / f"compare-{id_a}-vs-{id_b}.md"
    out.write_text(report, encoding="utf-8")
    print(report)
    print(f"Wrote {out.as_posix()}")


if __name__ == "__main__":
    main()
