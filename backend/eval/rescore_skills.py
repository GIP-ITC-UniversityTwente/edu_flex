"""Re-score a saved skill-suggestion run against the current labels, without calling the model.

Use it after a label change, so earlier runs stay comparable with new ones:
    python -m eval.rescore_skills eval/results/<run>.json [--cases eval/skill_cases.jsonl]

Recomputes skill and prerequisite precision/recall from each saved output; validity,
off-schema, latency and token numbers are kept as recorded. Writes <run>-rescored.json/.md
with the new cases_sha and a "rescored_from" field in the meta.
"""
import argparse
import json
import sys
from pathlib import Path

from eval.run_eval import EVAL_DIR, file_sha, skill_scores, summarise
from eval.run_skills_eval import SKILL_METRICS, string_list, write_markdown


def rescore_result(result, case):
    out = result.get("output")
    if not result.get("valid") or not isinstance(out, dict):
        return result
    result = dict(result)
    result["skills_precision"], result["skills_recall"] = skill_scores(out["skills"], case["expected_skills"])
    if case["kind"] == "course":
        prereqs = out.get("prerequisite_skills") if string_list(out.get("prerequisite_skills")) else []
        result["prereq_precision"], result["prereq_recall"] = skill_scores(prereqs, case["expected_prerequisites"])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("result", help="saved skills run (.json)")
    parser.add_argument("--cases", default=str(EVAL_DIR / "skill_cases.jsonl"))
    args = parser.parse_args()

    data = json.loads(Path(args.result).read_text(encoding="utf-8"))
    meta = dict(data["meta"])
    if meta.get("suite") != "skills":
        print("not a skills run", file=sys.stderr)
        return 2
    cases = [json.loads(line) for line in Path(args.cases).read_text(encoding="utf-8").splitlines() if line.strip()]
    by_id = {c["id"]: c for c in cases}
    if set(by_id) != set(data["runs"]):
        print("case ids differ between the run and the cases file", file=sys.stderr)
        return 2

    runs = {cid: [rescore_result(r, by_id[cid]) for r in rs] for cid, rs in data["runs"].items()}
    meta["rescored_from"] = meta["run_id"]
    meta["run_id"] = f"{meta['run_id']}-rescored"
    meta["cases_sha"] = file_sha(args.cases)
    summary = summarise(runs, cases, meta["repeats"], SKILL_METRICS)

    out_dir = EVAL_DIR / "results"
    (out_dir / f"{meta['run_id']}.json").write_text(
        json.dumps({"meta": meta, "summary": summary, "runs": runs}, indent=1, ensure_ascii=False), encoding="utf-8")
    write_markdown(out_dir / f"{meta['run_id']}.md", meta, summary, runs, cases)
    print(f"Wrote eval/results/{meta['run_id']}.md and .json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
