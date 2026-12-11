"""Phase 3 step 3d, measurement only: do cheap per-request signals separate the
runs whose path misses (hit@5 = 0) from those that hit? No model calls: the
skills saved in a result file are replayed through the path tools on the
snapshot (vector order, chain builder, demote levels; the replayed path must
equal the saved one), and course vectors come from the snapshot.

Reports per signal the AUC (P(signal of a hit > signal of a miss), 0.5 = no
separation) with a 95% case-bootstrap interval, and the precision and recall of
flagging the lowest 20% of runs. Result on baseline-v9: no signal is reliable
(evaluation.md, "Phase 3: confidence signals"); kept for reproducibility.

Usage (from backend/): python -m eval.score_confidence eval/results/<run>.json
"""
import json
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from eval.run_eval import EVAL_DIR, SnapshotCatalog, course_keys, course_ranks_from_labels
from src.agent.course_vectors import embed, query_text
from src.agent.embeddings import encode
from src.agent.tools.path_tools import build_path, search_courses

result = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
cases = {json.loads(l)["id"]: json.loads(l) for l in open(EVAL_DIR / "cases.jsonl", encoding="utf-8")}
courses = json.loads((EVAL_DIR / "data" / "courses_snapshot.json").read_text(encoding="utf-8"))
by_title = {c["title"]: c for c in courses}
catalog = SnapshotCatalog(courses, "vector", course_ranks_from_labels(EVAL_DIR / "data" / "course_levels.json"))
ids = [c["id"] for c in courses]
matrix = np.stack([catalog.vectors[i] for i in ids])

rows = []
for cid, runs in result["runs"].items():
    case = cases[cid]
    for run in runs:
        out = run.get("output")
        if not out or run.get("hit_at_k") is None or not out["target_skills"]:
            continue  # only runs with a path to judge (excludes off-topic / no-goal)
        target = out["target_skills"]
        q = embed([query_text(target)])[0]
        sims = np.sort(matrix @ q)[::-1]
        offered = search_courses(target, out.get("level"), catalog, "demote")
        path = build_path(out["current_skills"], target, offered, "chain")
        titles = [t["title"] for t in path.trajectory]
        assert titles == out["path"], (cid, titles, out["path"])
        path_vecs = [catalog.vectors[by_title[t]["id"]] for t in titles if t in by_title]
        path_sims = [float(v @ q) for v in path_vecs[:5]]
        # grounding: for each target skill, best similarity to any skill the path teaches
        taught = [s for t in titles for s in (by_title.get(t, {}).get("skills_gained") or [])]
        if taught:
            te, se = encode(target, cache=False), encode(taught, cache=False)
            best = (te @ se.T).max(axis=1)
            grounding, weakest = float(best.mean()), float(best.min())
        else:
            grounding = weakest = 0.0
        rows.append({
            "case": cid, "kind": case["kind"], "miss": run["hit_at_k"] == 0,
            # higher = more confident for every signal below
            "top1_sim": float(sims[0]),
            "top5_mean_sim": float(sims[:5].mean()),
            "margin_1_10": float(sims[0] - sims[9]),
            "path_mean_sim": statistics.fmean(path_sims) if path_sims else 0.0,
            "path_first_sim": path_sims[0] if path_sims else 0.0,
            "grounding_mean": grounding,
            "grounding_min": weakest,
            "coverage": run.get("target_coverage") or 0.0,
            "n_target": float(len(target)),
            "input_chars": float(len(case["description"])),
            "level_known": float(out.get("level") is not None),
        })

signals = [k for k in rows[0] if k not in ("case", "kind", "miss")]
print(f"runs with a path to judge: {len(rows)}, misses: {sum(r['miss'] for r in rows)} "
      f"in {len({r['case'] for r in rows if r['miss']})} cases")


def auc(rs, key):
    """P(signal of a hit > signal of a miss); 0.5 = no separation."""
    hits = [r[key] for r in rs if not r["miss"]]
    misses = [r[key] for r in rs if r["miss"]]
    if not hits or not misses:
        return None
    wins = sum((h > m) + 0.5 * (h == m) for h in hits for m in misses)
    return wins / (len(hits) * len(misses))


by_case = defaultdict(list)
for r in rows:
    by_case[r["case"]].append(r)
case_ids = sorted(by_case)
rng = random.Random(0)
print(f"\n{'signal':16} AUC   95% CI (case bootstrap, 2000)")
for key in signals:
    point = auc(rows, key)
    boots = []
    for _ in range(2000):
        sample = [r for c in (rng.choice(case_ids) for _ in case_ids) for r in by_case[c]]
        a = auc(sample, key)
        if a is not None:
            boots.append(a)
    boots.sort()
    print(f"{key:16} {point:.3f} [{boots[int(0.025 * len(boots))]:.3f}, {boots[int(0.975 * len(boots))]:.3f}]")

# Flag the lowest 20% by the best signal: how many flagged runs are misses?
for key in signals:
    ranked = sorted(rows, key=lambda r: r[key])
    k = len(rows) // 5
    flagged = ranked[:k]
    base = sum(r["miss"] for r in rows) / len(rows)
    print(f"flag lowest 20% by {key:16}: {sum(r['miss'] for r in flagged)}/{k} misses "
          f"(precision {sum(r['miss'] for r in flagged) / k:.2f}, base rate {base:.2f}), "
          f"recall {sum(r['miss'] for r in flagged) / max(1, sum(r['miss'] for r in rows)):.2f}")

print("\nmisses by kind:", dict(sorted(defaultdict(int, {k: sum(1 for r in rows if r['miss'] and r['kind'] == k) for k in {r['kind'] for r in rows}}).items())))
print("miss cases:", sorted({(r['case'], r['kind'], sum(x['miss'] for x in by_case[r['case']])) for r in rows if r['miss']}))
