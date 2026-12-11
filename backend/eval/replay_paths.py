"""Replay the path builder on the skills saved in a main-eval run, without calling the model.

The builder is deterministic given its inputs, so a behaviour-preserving change
to matching code must reproduce every saved path and skills_missing exactly:
    python -m eval.replay_paths eval/results/<run>.json [--courses eval/data/courses_snapshot.json]

The course order is the run's own (`course_order` in its meta; creation order
for runs before Phase 2), and so is the vector query (`course_query`; target
skills only for runs before F23/D29, else with each case's description from --cases). Exit 0 when every run matches, 1 otherwise. Also prints the builder's time per
request, so speed-ups can be measured without the LLM's noise.
"""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

from eval.run_eval import EVAL_DIR, SnapshotCatalog, course_ranks_from_labels, file_sha
from src.agent.tools.path_tools import build_path, catalogue_fit, search_courses


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("result", help="saved main-eval run (.json)")
    parser.add_argument("--courses", default=str(EVAL_DIR / "data" / "courses_snapshot.json"))
    parser.add_argument("--cases", default=str(EVAL_DIR / "cases.jsonl"))
    args = parser.parse_args()

    data = json.loads(Path(args.result).read_text(encoding="utf-8"))
    if data["meta"].get("suite") not in (None, "main"):
        print("not a main-eval run", file=sys.stderr)
        return 2
    if file_sha(args.courses) != data["meta"]["courses_sha"]:
        print(f"courses_sha differs: run {data['meta']['courses_sha']}, file {file_sha(args.courses)}",
              file=sys.stderr)
        return 2
    courses = json.loads(Path(args.courses).read_text(encoding="utf-8"))
    order = data["meta"].get("course_order", "created")  # runs before Phase 2 used creation order
    builder = data["meta"].get("builder", "first-fit")  # runs before the chain option used first-fit
    course_rank = (course_ranks_from_labels(EVAL_DIR / "data" / "course_levels.json")
                   if data["meta"].get("course_levels") == "demote" else None)
    query = data["meta"].get("course_query", "skills")  # runs before D29 used the target skills only
    fit_mode = data["meta"].get("catalogue_fit", "off")  # runs before F24 had no catalogue fit
    descriptions = {}
    if query != "skills" or fit_mode == "on":
        if file_sha(args.cases) != data["meta"]["cases_sha"]:
            print("cases_sha differs from the run", file=sys.stderr)
            return 2
        lines = Path(args.cases).read_text(encoding="utf-8").splitlines()
        descriptions = {c["id"]: c["description"] for c in (json.loads(x) for x in lines if x.strip())}
    catalog = SnapshotCatalog(courses, order, course_rank, query=query)
    levels = "demote" if course_rank is not None else "off"

    checked, mismatches, seconds = 0, [], []
    for case_id, runs in data["runs"].items():
        for i, run in enumerate(runs):
            out = run.get("output")
            if not out:
                continue
            start = time.perf_counter()
            offered = search_courses(out["target_skills"], out.get("level"), catalog, levels,
                                     bool(data["meta"].get("rerank")),
                                     learner_text=descriptions.get(case_id))
            fit = catalogue_fit(out["target_skills"], offered, catalog, descriptions.get(case_id), fit_mode)
            result = build_path(out["current_skills"], out["target_skills"], offered, builder, fit)
            seconds.append(time.perf_counter() - start)
            checked += 1
            path = [t["title"] for t in result.trajectory]
            if path != out["path"] or result.skills_missing != out["skills_missing"]:
                mismatches.append((case_id, i))

    print(f"course order {order}, query {query}, catalogue fit {fit_mode}, builder {builder}, levels {data['meta'].get('course_levels', 'off')}; replayed {checked} runs: {checked - len(mismatches)} identical, {len(mismatches)} differ")
    if mismatches:
        print("differ:", mismatches[:20])
    if seconds:
        print(f"builder time per request: mean {statistics.mean(seconds):.3f} s, "
              f"median {statistics.median(seconds):.3f} s, max {max(seconds):.3f} s")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
