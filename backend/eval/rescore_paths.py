"""Re-build the paths of a saved main-eval run with another course order, without calling the model.

The skills each repeat extracted are kept, so a change to course selection is
measured on identical inputs (no LLM noise; no requests):
    python -m eval.rescore_paths eval/results/<run>.json --order vector --label <name>
        [--courses eval/data/courses_snapshot.json]
    python -m eval.compare eval/results/<run>.json eval/results/<new>.json

Path metrics (hit rate, path precision, coverage, violations, path length) and
the skill scores are recomputed with run_eval's scoring; retries, LLM latency
and tokens are kept as recorded; total latency is dropped (it would mix old
LLM time with new builder time). Builder time is printed instead.

Check first with --order created: on the run's own course data that must give
back every saved path (the script reports how many paths are identical).
"""
import argparse
import json
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

from eval.run_eval import (BUILDERS, EVAL_DIR, SnapshotCatalog, file_sha, git_commit, path_score, summarise,
                           write_markdown)
from eval.score_levels import RANK, load_ranks
from src.agent.course_vectors import QUERY_MODES
from src.agent.tools.path_tools import CATALOGUE_FIT_MODES, Profile, build_path, catalogue_fit, search_courses

LEVEL_NAMES = {rank: name for name, rank in RANK.items()}

KEPT = ("profile_errors", "retries", "llm_latency_s", "prompt_tokens", "completion_tokens")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("result", help="saved main-eval run (.json)")
    parser.add_argument("--order", choices=["created", "vector", "hybrid"], required=True)
    parser.add_argument("--builder", choices=list(BUILDERS), default="chain-soft")
    parser.add_argument("--level-filter", choices=["drop", "demote"],
                        help="oracle experiment: drop, or move to the end, courses two levels from the "
                             "labelled learner level")
    parser.add_argument("--learner-level", choices=["label", "predicted"], default="label",
                        help="learner level for --level-filter: the reviewed label, or the level the run's profile predicted")
    parser.add_argument("--rerank", action="store_true",
                        help="reorder the top of the course order with the cross-encoder (before --level-filter)")
    parser.add_argument("--query-text", choices=QUERY_MODES, default="skills",
                        help="vector query (F23): target skills only (default, the saved runs up to v9), "
                             "or with the case's description: mean of the two embeddings, or concat into one")
    parser.add_argument("--catalogue-fit", choices=CATALOGUE_FIT_MODES,
                        help="F24 catalogue fit; default: as the saved run (off for runs before F24)")
    parser.add_argument("--label", required=True)
    parser.add_argument("--cases", default=str(EVAL_DIR / "cases.jsonl"))
    parser.add_argument("--courses", default=str(EVAL_DIR / "data" / "courses_snapshot.json"))
    args = parser.parse_args()

    data = json.loads(Path(args.result).read_text(encoding="utf-8"))
    src_meta = data["meta"]
    if src_meta.get("suite") not in (None, "main"):
        print("not a main-eval run", file=sys.stderr)
        return 2
    if file_sha(args.cases) != src_meta["cases_sha"]:
        print("cases_sha differs from the run; re-score skills separately first", file=sys.stderr)
        return 2
    cases = [json.loads(line) for line in Path(args.cases).read_text(encoding="utf-8").splitlines() if line.strip()]
    by_id = {c["id"]: c for c in cases}
    courses = json.loads(Path(args.courses).read_text(encoding="utf-8"))
    by_title = {c["title"]: c for c in courses}
    k = src_meta["k"]
    course_rank, learner_rank = None, {}
    if args.level_filter:
        course_rank, learner_rank = load_ranks(EVAL_DIR / "data" / "course_levels.json",
                                               EVAL_DIR / "data" / "case_levels.json")
    catalog = SnapshotCatalog(courses, args.order, course_rank, query=args.query_text)
    fit_mode = args.catalogue_fit or src_meta.get("catalogue_fit", "off")

    runs, same_path, rebuilt, seconds = {}, 0, 0, []
    for case_id, reps in data["runs"].items():
        runs[case_id] = []
        for old in reps:
            out = old.get("output")
            if not old.get("valid") or not out:
                runs[case_id].append(dict(old, total_latency_s=None))
                continue
            profile = Profile(title=out.get("title") or "", description=out.get("description") or "",
                              level=out.get("level"), current_skills=out["current_skills"],
                              target_skills=out["target_skills"])
            learner = (LEVEL_NAMES.get(learner_rank.get(case_id)) if args.learner_level == "label"
                       else out.get("level"))
            start = time.perf_counter()
            offered = search_courses(profile.target_skills, learner, catalog,
                                     args.level_filter or "off", args.rerank,
                                     learner_text=by_id[case_id]["description"])
            fit = catalogue_fit(profile.target_skills, offered, catalog, by_id[case_id]["description"], fit_mode)
            path = build_path(profile.current_skills, profile.target_skills, offered, args.builder, fit)
            seconds.append(time.perf_counter() - start)
            new = path_score(by_id[case_id], profile, path, by_title, k)
            if "description" not in out:
                new["output"].pop("description")  # older runs did not save it
            if "level" not in out:
                new["output"].pop("level")  # runs before the learner level
            new.update({key: old.get(key) for key in KEPT})
            new["total_latency_s"] = None
            runs[case_id].append(new)
            rebuilt += 1
            same_path += new["output"]["path"] == out["path"]

    run_id = f"{datetime.now():%Y%m%d-%H%M}-{src_meta['provider']}-{args.label}"
    meta = dict(src_meta, run_id=run_id, rescored_from=src_meta["run_id"], course_order=args.order,
                builder=args.builder, rerank=args.rerank, query_text=args.query_text, level_filter=args.level_filter,
                catalogue_fit=fit_mode,
                learner_level=args.learner_level if args.level_filter else None,
                courses_sha=file_sha(args.courses), git=git_commit())
    summary = summarise(runs, cases, meta["repeats"])
    out_dir = EVAL_DIR / "results"
    (out_dir / f"{run_id}.json").write_text(
        json.dumps({"meta": meta, "summary": summary, "runs": runs}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    write_markdown(out_dir / f"{run_id}.md", meta, summary, runs, cases)

    print(f"rebuilt {rebuilt} paths with order={args.order}, builder={args.builder}: {same_path} identical to the saved run")
    if seconds:
        print(f"builder time per request: mean {statistics.mean(seconds):.3f} s, "
              f"median {statistics.median(seconds):.3f} s")
    print(f"Wrote eval/results/{run_id}.md and .json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
