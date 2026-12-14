"""Re-score a saved main-eval run against the current labels, without calling the model.

Use it after a label change (expected skills, acceptable courses, must_not_include),
so earlier runs stay comparable with new ones:
    python -m eval.rescore_labels eval/results/<run>.json [--cases eval/cases.jsonl]

Recomputes the label-based metrics (skill precision/recall, hit@k, path precision,
violations) from each saved output with run_eval.score_output. Profiles and paths are
kept as saved; validity, coverage, path length, latency and tokens are unchanged.
The descriptions must be unchanged too (the run's paths depend on them): only label
fields may differ. Writes <run>-rescored.json/.md with the new cases_sha and a
"rescored_from" field in the meta. Follow-up suite runs (suite "followup", D42) are
re-scored too, with their extra metrics (pass --cases eval/followup_cases.jsonl).
"""
import argparse
import json
import sys
from pathlib import Path

from eval.run_eval import EVAL_DIR, file_sha, score_output, summarise, write_markdown
from eval.stats import FOLLOWUP_METRICS, METRICS


def rescore_result(result, case, by_title, k):
    out = result.get("output")
    if not result.get("valid") or not isinstance(out, dict):
        return result
    profile = {"title": out.get("title"), "description": out.get("description"), "level": out.get("level")}
    scored = score_output(case, profile, out["current_skills"], out["target_skills"],
                          [{"title": t} for t in out["path"]],
                          {"skills_missing": out["skills_missing"]}, by_title, k)
    new = dict(result)
    new.update(scored)
    new["output"] = out  # keep the saved output exactly (older runs lack some fields)
    return new


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("result", help="saved main-eval run (.json)")
    parser.add_argument("--cases", default=str(EVAL_DIR / "cases.jsonl"))
    parser.add_argument("--courses", default=str(EVAL_DIR / "data" / "courses_snapshot.json"))
    args = parser.parse_args()

    data = json.loads(Path(args.result).read_text(encoding="utf-8"))
    meta = dict(data["meta"])
    if meta.get("suite") not in (None, "main", "followup"):
        print("not a main-eval or follow-up run", file=sys.stderr)
        return 2
    metrics = METRICS + FOLLOWUP_METRICS if meta.get("suite") == "followup" else METRICS
    if file_sha(args.courses) != meta["courses_sha"]:
        print("courses_sha differs from the run; use the run's course snapshot", file=sys.stderr)
        return 2
    cases = [json.loads(line) for line in Path(args.cases).read_text(encoding="utf-8").splitlines() if line.strip()]
    by_id = {c["id"]: c for c in cases}
    if set(by_id) != set(data["runs"]):
        print("case ids differ between the run and the cases file", file=sys.stderr)
        return 2

    courses = json.loads(Path(args.courses).read_text(encoding="utf-8"))
    by_title = {c["title"]: c for c in courses}
    runs = {cid: [rescore_result(r, by_id[cid], by_title, meta["k"]) for r in rs]
            for cid, rs in data["runs"].items()}
    meta["rescored_from"] = meta["run_id"]
    meta["run_id"] = f"{meta['run_id']}-rescored"
    meta["cases_sha"] = file_sha(args.cases)
    if meta.get("suite") == "followup":
        meta["metrics"] = metrics
    summary = summarise(runs, cases, meta["repeats"], metrics)

    out_dir = EVAL_DIR / "results"
    (out_dir / f"{meta['run_id']}.json").write_text(
        json.dumps({"meta": meta, "summary": summary, "runs": runs}, indent=1, ensure_ascii=False), encoding="utf-8")
    write_markdown(out_dir / f"{meta['run_id']}.md", meta, summary, runs, cases, metrics)
    print(f"Wrote eval/results/{meta['run_id']}.md and .json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
