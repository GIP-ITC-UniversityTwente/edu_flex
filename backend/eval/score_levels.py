"""Score how well the difficulty of path courses fits the learner, for saved main-eval runs.

No model calls: reads the paths a run saved, the course levels
(eval/data/course_levels.json) and the learner entry levels
(eval/data/case_levels.json). Levels are beginner < intermediate < advanced;
gap = course level - learner level.
    python -m eval.score_levels <run>.json             # one run
    python -m eval.score_levels <A>.json <B>.json      # paired comparison, B - A

Metrics per request (lower is better; None when the case has no learner level
or the path is empty; courses without a level label are skipped):
- level mismatch: share of path courses two levels away (beginner learner and
  advanced course, or the reverse)
- too hard: share of path courses above the learner's level
- too easy: share of path courses below the learner's level
- first too hard: 1 if the first course is above the learner's level
"""
import argparse
import json
import sys
from pathlib import Path

from eval.run_eval import EVAL_DIR
from eval.stats import case_mean, case_values, paired_bootstrap, verdict
from src.agent.course_levels import RANK, level_filter  # noqa: F401  (shared with the route)

METRICS = [
    ("level_mismatch", "level mismatch (2 levels away)"),
    ("too_hard", "too hard (above learner level)"),
    ("too_easy", "too easy (below learner level)"),
    ("first_too_hard", "first course too hard"),
]


def load_levels(course_levels, case_levels, courses):
    by_id = json.loads(Path(course_levels).read_text(encoding="utf-8"))["labels"]
    snapshot = json.loads(Path(courses).read_text(encoding="utf-8"))
    title_level = {}
    for c in snapshot:  # duplicate titles (F17 a): the first labelled row wins
        label = by_id.get(str(c["id"]))
        if label and c["title"] not in title_level:
            title_level[c["title"]] = RANK[label["level"]]
    learners = json.loads(Path(case_levels).read_text(encoding="utf-8"))["levels"]
    learner_level = {k: RANK[v["level"]] for k, v in learners.items() if v.get("level")}
    return title_level, learner_level


def load_ranks(course_levels, case_levels):
    """(course id -> rank, case id -> rank) from the label files."""
    by_id = json.loads(Path(course_levels).read_text(encoding="utf-8"))["labels"]
    learners = json.loads(Path(case_levels).read_text(encoding="utf-8"))["levels"]
    return ({k: RANK[v["level"]] for k, v in by_id.items()},
            {k: RANK[v["level"]] for k, v in learners.items() if v.get("level")})


def score_run(path_titles, learner, title_level):
    if learner is None:
        return {key: None for key, _ in METRICS}
    gaps = [title_level[t] - learner for t in path_titles if t in title_level]
    if not gaps:
        return {key: None for key, _ in METRICS}
    n = len(gaps)
    return {
        "level_mismatch": sum(abs(g) == 2 for g in gaps) / n,
        "too_hard": sum(g > 0 for g in gaps) / n,
        "too_easy": sum(g < 0 for g in gaps) / n,
        "first_too_hard": float(gaps[0] > 0),
    }


def scored_runs(result_file, title_level, learner_level):
    data = json.loads(Path(result_file).read_text(encoding="utf-8"))
    runs = {}
    for case_id, reps in data["runs"].items():
        runs[case_id] = []
        for r in reps:
            out = r.get("output") or {}
            runs[case_id].append(score_run(out.get("path") or [], learner_level.get(case_id), title_level))
    return data["meta"]["run_id"], runs


def learner_level_accuracy(result_file, learner_level):
    """(exact, within one level, cases) of the profile's predicted level against the
    labelled learner level, case-weighted; None if the run saved no levels."""
    data = json.loads(Path(result_file).read_text(encoding="utf-8"))
    if not any("level" in (r.get("output") or {}) for reps in data["runs"].values() for r in reps):
        return None
    exact, near = {}, {}
    for case_id, reps in data["runs"].items():
        label = learner_level.get(case_id)
        for r in reps:
            out = r.get("output")
            if label is None or not out:
                continue
            pred = RANK.get(out.get("level"))  # missing or unknown counts as wrong
            exact.setdefault(case_id, []).append(float(pred == label))
            near.setdefault(case_id, []).append(float(pred is not None and abs(pred - label) <= 1))
    if not exact:
        return None
    return case_mean(exact), case_mean(near), len(exact)


def fmt(x, signed=False):
    return "-" if x is None else (f"{x:+.3f}" if signed else f"{x:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("runs", nargs="+", help="one run, or A and B")
    parser.add_argument("--course-levels", default=str(EVAL_DIR / "data" / "course_levels.json"))
    parser.add_argument("--case-levels", default=str(EVAL_DIR / "data" / "case_levels.json"))
    parser.add_argument("--courses", default=str(EVAL_DIR / "data" / "courses_snapshot.json"))
    args = parser.parse_args()
    if len(args.runs) > 2:
        parser.error("give one run or two (A B)")

    title_level, learner_level = load_levels(args.course_levels, args.case_levels, args.courses)
    scored = [scored_runs(f, title_level, learner_level) for f in args.runs]

    if len(scored) == 1:
        run_id, runs = scored[0]
        print(f"# Level fit: {run_id}\n\n| metric | value | cases |\n|---|---|---|")
        acc = learner_level_accuracy(args.runs[0], learner_level)
        if acc:
            print(f"| predicted learner level = label | {acc[0]:.3f} | {acc[2]} |")
            print(f"| predicted learner level within one | {acc[1]:.3f} | {acc[2]} |")
        for key, label in METRICS:
            vals = case_values(runs, key)
            print(f"| {label} | {fmt(case_mean(vals) if vals else None)} | {len(vals)} |")
        return 0

    (id_a, runs_a), (id_b, runs_b) = scored
    print(f"# Level fit: {id_a} (A) vs {id_b} (B)\n\nPaired two-level bootstrap, 95% interval for B - A; "
          "lower is better.\n\n| metric | A | B | B - A | 95% CI | verdict |\n|---|---|---|---|---|---|")
    for key, label in METRICS:
        res = paired_bootstrap(case_values(runs_a, key), case_values(runs_b, key))
        if res is None:
            print(f"| {label} | - | - | - | - | n/a |")
            continue
        print(f"| {label} | {fmt(res['mean_a'])} | {fmt(res['mean_b'])} | {fmt(res['diff'], True)} | "
              f"[{fmt(res['ci_low'], True)}, {fmt(res['ci_high'], True)}] | {verdict(res, False)} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
