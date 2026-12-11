"""Check that the route's pgvector order matches the eval's Python order (read-only).

For the target skills saved in a main-eval run (with each case's description
for the "mean" query, F23), compare the course order from ordered_courses_sql()
(live database, stored vectors) with order_courses() (snapshot, vectors computed
here), and the paths the builder makes from each:
    python -m eval.check_vector_order eval/results/<run>.json [--courses ...] [--query mean]

Also checks that every stored vector equals the one computed from the snapshot
text. Needs DATABASE_URL in .env; only reads. Exit 0 when all paths match.
"""
import argparse
import copy
import json
import sys
from pathlib import Path

import numpy as np

from eval.run_eval import EVAL_DIR, order_courses
from src.agent.course_vectors import QUERY_MODES


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("result", help="saved main-eval run (.json)")
    parser.add_argument("--courses", default=str(EVAL_DIR / "data" / "courses_snapshot.json"))
    parser.add_argument("--cases", default=str(EVAL_DIR / "cases.jsonl"))
    parser.add_argument("--query", choices=QUERY_MODES, default="mean")
    args = parser.parse_args()

    from src import create_app
    from src.agent.course_vectors import course_text, ordered_courses_sql, snapshot_vectors, text_sha
    from src.agent.tools.trajectory_builder import build_trajectory
    from src.models import CourseEmbedding

    courses = json.loads(Path(args.courses).read_text(encoding="utf-8"))
    vectors = snapshot_vectors(courses)
    lines = Path(args.cases).read_text(encoding="utf-8").splitlines()
    descriptions = {c["id"]: c["description"] for c in (json.loads(x) for x in lines if x.strip())}
    targets = {}
    for case_id, reps in json.loads(Path(args.result).read_text(encoding="utf-8"))["runs"].items():
        for run in reps:
            out = run.get("output")
            if out and out["target_skills"]:
                targets[(tuple(out["target_skills"]), descriptions[case_id])] = out["current_skills"]

    app = create_app()
    with app.app_context():
        stored = {row.course_id: row for row in CourseEmbedding.query.all()}
        by_id = {c["id"]: c for c in courses}
        missing = sorted(set(by_id) - set(stored))
        stale = sorted(i for i in by_id if i in stored and stored[i].text_sha != text_sha(course_text(by_id[i])))
        max_diff = max((float(np.abs(np.asarray(stored[i].embedding) - vectors[i]).max())
                        for i in by_id if i in stored), default=None)
        print(f"stored vectors: {len(stored)}; missing {missing or 'none'}; stale {stale or 'none'}; "
              f"max abs difference to snapshot vectors {max_diff}")

        same_order = same_path = 0
        differ = []
        for (target, text), current in targets.items():
            sql = ordered_courses_sql(list(target), text, args.query)
            py = order_courses(courses, list(target), "vector", vectors, text, args.query)
            same_order += [c["id"] for c in sql] == [c["id"] for c in py]
            path_sql = [t["title"] for t in build_trajectory(list(current), list(target), copy.deepcopy(sql))[0]]
            path_py = [t["title"] for t in build_trajectory(list(current), list(target), copy.deepcopy(py))[0]]
            if path_sql == path_py:
                same_path += 1
            else:
                differ.append(target[:3])
    print(f"query {args.query}: {len(targets)} distinct (target list, description) pairs: same course order {same_order}, same path {same_path}")
    if differ:
        print("paths differ for:", differ[:10])
    return 0 if not differ else 1


if __name__ == "__main__":
    sys.exit(main())
