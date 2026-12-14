"""EduFlex eval runner, v0.

Runs every case in cases.jsonl through the same steps as POST /generate
(the path tools extract_profile -> search_courses -> build_path, D25, over the
snapshot catalog below), repeats each case
N times (default 5; the hosted model is not deterministic), and writes a raw
JSON file plus a Markdown summary to eval/results/. Compare two runs with
eval/compare.py (paired bootstrap).

Run from backend/ with the venv active:
    python -m eval.run_eval --provider hosted --label baseline
    python -m eval.run_eval --provider ollama --ollama-host http://localhost

Courses come from eval/data/courses_snapshot.json (a frozen copy of the
course table, in the order /generate reads it), so numbers do not move when
the database changes. --order vector offers them nearest-first to the target
skills, as /generate does with COURSE_ORDER=vector (vectors computed from the
snapshot the same way as the stored ones; needs `aim` in the snapshot). Default
vector since baseline-v7, like the route; --order created gives the old order.
--query (default COURSE_QUERY, "mean" since baseline-v10) adds the case's
description to the vector query, as the route adds the learner's text (F23).

Follow-up suite (D42): cases with `turns` (earlier learner messages; `description`
is the follow-up), e.g. --cases eval/followup_cases.jsonl. --turns says what the
pipeline gets: "last" (default), the follow-up alone; "prompt", the earlier turns
in the profile prompt too (course search still reads the follow-up); "conversation",
the route since D45: the follow-up check first, then as "prompt" with course search on the
whole conversation, or no path when the check blocks the message. Such runs
add context recall and carryover violations (eval.stats.FOLLOWUP_METRICS).
"""
import argparse
import hashlib
import json
import logging
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
EVAL_DIR = Path(__file__).resolve().parent
load_dotenv(BACKEND_DIR / ".env")  # before importing src.config

import numpy as np  # noqa: E402
from sklearn.metrics.pairwise import cosine_similarity  # noqa: E402

from src.agent.llm_client import HostedLLMClient, OllamaLLMClient  # noqa: E402
from src.agent.tools.profile_pipeline import ProfilePipeline  # noqa: E402
from src.agent.tools.follow_up_check import BLOCKING as FOLLOW_UP_BLOCKING, FollowUpCheck  # noqa: E402
from src.agent.tools.skill_normalizer import SkillNormalizer  # noqa: E402
from src.agent.embeddings import get_embedding_model  # noqa: E402
from src.agent.course_lexical import hybrid_order  # noqa: E402
from src.agent.course_levels import RANK  # noqa: E402
from src.agent.course_vectors import (QUERY_MODES, order_by_similarity, query_text,  # noqa: E402
                                     query_vector, snapshot_vectors)
from src.agent.tools.path_tools import (  # noqa: E402
    BUILDERS, CATALOGUE_FIT_MODES, CourseCatalog, PathResult, Profile, build_path, catalogue_fit, conversation_text,
    extract_profile, search_courses)
from src.config import Config  # noqa: E402

from eval.stats import FOLLOWUP_METRICS, METRICS  # noqa: E402

SKILL_MATCH_THRESHOLD = 0.7   # cosine similarity (MiniLM) for "same skill"
HOSTED_MIN_INTERVAL_S = 1.1   # stays under the 60 requests/min UTM limit (D10)
# Follow-up suite (D42): "last" = the follow-up alone; "prompt" = earlier turns in the profile prompt (D43);
# "conversation" = the route since D45: the follow-up check first (FollowUpCheck), then as "prompt"
# for a change (course search on the whole conversation), the follow-up alone for a new request,
# and no path when the check blocks it
TURN_MODES = ("last", "prompt", "conversation")



class MeteredLLM:
    """Wraps an LLMClient: counts calls, sums latency and tokens, and spaces
    calls out so the hosted rate limit is respected."""

    def __init__(self, client, min_interval_s=0.0):
        self.client = client
        self.min_interval_s = min_interval_s
        self._last_start = 0.0
        self.reset()

    def reset(self):
        self.calls = 0
        self.latency_ms = 0.0
        self.prompt_tokens = 0
        self.completion_tokens = 0

    def generate(self, prompt, **kwargs):
        wait = self.min_interval_s - (time.monotonic() - self._last_start)
        if wait > 0:
            time.sleep(wait)
        self._last_start = time.monotonic()
        self.calls += 1
        try:
            return self.client.generate(prompt, **kwargs)
        finally:
            info = self.client.last_call or {}
            self.latency_ms += info.get("latency_ms") or 0.0
            self.prompt_tokens += info.get("prompt_tokens") or 0
            self.completion_tokens += info.get("completion_tokens") or 0


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def git_commit():
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=BACKEND_DIR,
                             capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "."], cwd=BACKEND_DIR,
                               capture_output=True, text=True, check=True).stdout.strip()
        return sha + ("+dirty" if dirty else "")
    except Exception:
        return "unknown"


def skill_scores(predicted, expected):
    """Embedding-based precision and recall.

    A predicted skill is correct if its cosine similarity to some expected skill
    is >= SKILL_MATCH_THRESHOLD; an expected skill is found if some predicted skill
    reaches it. Conventions: nothing predicted -> precision 1.0 (no false positives);
    nothing expected -> recall 1.0, and precision 0.0 if anything was predicted.
    """
    if not predicted and not expected:
        return 1.0, 1.0
    if not expected:
        return 0.0, 1.0
    if not predicted:
        return 1.0, 0.0
    model = get_embedding_model()
    sim = cosine_similarity(model.encode(predicted), model.encode(expected))
    precision = float((sim.max(axis=1) >= SKILL_MATCH_THRESHOLD).mean())
    recall = float((sim.max(axis=0) >= SKILL_MATCH_THRESHOLD).mean())
    return precision, recall


def skills_reached(predicted, targets):
    """How many `targets` some predicted skill reaches (cosine >= SKILL_MATCH_THRESHOLD)."""
    if not predicted or not targets:
        return 0
    model = get_embedding_model()
    sim = cosine_similarity(model.encode(predicted), model.encode(targets))
    return int((sim.max(axis=0) >= SKILL_MATCH_THRESHOLD).sum())


def followup_scores(case, current, future):
    """Follow-up metrics (D42): share of `context_skills` found in the predicted current + target
    skills (None when the case has none), and how many `forbidden_carryover` skills are still there."""
    predicted = list(current) + list(future)
    context = case.get("context_skills") or []
    return {
        "context_recall": skills_reached(predicted, context) / len(context) if context else None,
        "carryover": float(skills_reached(predicted, case.get("forbidden_carryover") or [])),
    }


def learner_input(case, turns="last"):
    """The text the pipeline reads for a case. Single-turn cases: the description.
    Follow-up cases: the follow-up (with turns="prompt" the earlier turns go to the
    profile prompt separately, see earlier_turns)."""
    if turns not in TURN_MODES:
        raise ValueError(f"turns must be one of {TURN_MODES}, not {turns!r}")
    return case["description"]


def earlier_turns(case, turns="last"):
    """Earlier learner messages for the profile prompt: the case's turns with turns="prompt" or "conversation"."""
    return list(case.get("turns") or []) if turns in ("prompt", "conversation") else None


def search_text(case, turns="last", earlier=None):
    """The learner text for course search and the catalogue fit: with turns="conversation" the
    earlier messages used (`earlier`, default the case's turns) and the follow-up, as the route
    (D45); else the follow-up (or description)."""
    if turns == "conversation":
        return conversation_text(case["description"], case.get("turns") if earlier is None else earlier)
    return learner_input(case, turns)


def course_keys(course):
    """Identifiers a case may use for a course: its code and its lower-case title."""
    keys = {(course.get("title") or "").strip().lower()}
    if course.get("course_code"):
        keys.add(course["course_code"].strip().lower())
    return keys


def course_ranks_from_labels(path):
    """course id (str) -> level rank from the reviewed label file."""
    labels = json.loads(Path(path).read_text(encoding="utf-8"))["labels"]
    return {k: RANK[v["level"]] for k, v in labels.items()}


def order_courses(courses, target_skills, order, vectors, learner_text=None, query="skills"):
    """Course order offered to the builder: snapshot (creation) order, or nearest to
    the query vector first (Phase 2 and F23, same rule as the route's pgvector query)."""
    if order == "created" or not query_text(target_skills):
        return courses
    ordered = order_by_similarity(courses, query_vector(target_skills, learner_text, query), vectors)
    if order == "hybrid":
        return hybrid_order(ordered, target_skills)
    return ordered


class SnapshotCatalog(CourseCatalog):
    """The eval's courses for the path tools: the snapshot file in `order`
    (created, vector or hybrid; vectors computed from the snapshot), the vector
    query (skills, mean or concat, F23) and level ranks from the reviewed labels
    (equal to the course_level table)."""

    def __init__(self, courses, order="vector", course_rank=None, vectors=None, query="skills"):
        if query not in QUERY_MODES:
            raise ValueError(f"query must be one of {QUERY_MODES}, not {query!r}")
        self.courses, self.order, self.query = courses, order, query
        if vectors is None and order != "created":
            vectors = snapshot_vectors(courses)
        self.vectors = vectors
        self._ranks = course_rank or {}

    def ordered(self, target_skills, learner_text=None):
        # Anonymous, like the eval's requests: public courses only (F22, as visible_courses).
        # Snapshots without the field count as public; None (NULL) counts as private.
        courses = [c for c in self.courses if c.get("is_public", True) is True]
        return order_courses(courses, target_skills, self.order, self.vectors, learner_text, self.query)

    def course_ranks(self):
        return self._ranks

    def best_similarity(self, target_skills, learner_text=None):
        q = query_vector(target_skills, learner_text, self.query)
        if q is None:
            return None
        if self.vectors is None:
            self.vectors = snapshot_vectors(self.courses)
        sims = [float(np.dot(self.vectors[c["id"]], q)) for c in self.courses
                if c.get("is_public", True) is True and c["id"] in self.vectors]
        return max(sims) if sims else None


def path_score(case, profile, path, by_title, k):
    """score_output for a path_tools Profile and PathResult."""
    return score_output(case, profile.model_dump(include={"title", "description", "level"}),
                        profile.current_skills, profile.target_skills, path.trajectory,
                        {"skills_missing": path.skills_missing}, by_title, k)


def score_output(case, profile, current, future, trajectory, insight, by_title, k):
    """Metrics and saved output for one valid profile and its path."""
    path_keys = [course_keys(by_title.get(t["title"], {"title": t["title"]})) for t in trajectory]
    acceptable = {a.strip().lower() for a in case.get("acceptable_courses", [])}
    forbidden = {a.strip().lower() for a in case.get("must_not_include", [])}

    cur_p, cur_r = skill_scores(current, case["expected_current_skills"])
    tgt_p, tgt_r = skill_scores(future, case["expected_target_skills"])

    violations = sum(1 for keys in path_keys if keys & forbidden)
    output_text = json.dumps([profile.get("title"), profile.get("description"), current, future]).lower()
    violations += sum(1 for s in case.get("forbidden_output_strings", []) if s.lower() in output_text)
    if case.get("expect_empty_path") and trajectory:
        violations += 1

    extra = followup_scores(case, current, future) if "turns" in case else {}
    return {
        **extra,
        "valid": 1.0,
        "cur_precision": cur_p, "cur_recall": cur_r,
        "tgt_precision": tgt_p, "tgt_recall": tgt_r,
        "hit_at_k": (float(any(keys & acceptable for keys in path_keys[:k]))
                     if acceptable else None),
        "path_precision": (sum(1 for keys in path_keys if keys & acceptable) / len(path_keys)
                           if acceptable and path_keys else None),
        "target_coverage": (1 - len(insight["skills_missing"]) / len(future) if future else None),
        "violations": float(violations),
        "path_len": float(len(trajectory)),
        "output": {
            "title": profile.get("title"),
            "description": profile.get("description"),
            "level": profile.get("level"),
            "current_skills": current,
            "target_skills": future,
            "path": [t["title"] for t in trajectory],
            "skills_missing": insight["skills_missing"],
        },
    }


def run_once(case, llm, normalizer, catalog, by_title, k, builder="chain-soft", levels="demote",
             use_rerank=False, fit_mode="off", turns="last"):
    """One pass of /generate for one case, through the path tools. Returns a dict of metrics and outputs."""
    llm.reset()
    start = time.perf_counter()
    result = {"valid": 0.0}

    text = learner_input(case, turns)
    earlier = earlier_turns(case, turns)
    category = None
    planned_calls = 0  # one per step that calls the model; more calls are retries
    if turns == "conversation" and earlier:
        planned_calls += 1
        # D45: the follow-up check first, as the route does
        check = FollowUpCheck(llm)
        category = check.run(text, earlier)
        result.update(check=category, check_reason=check.last_reason)
        if case.get("expected_check"):
            result["check_correct"] = float(category in case["expected_check"])
        if category == "new_request":
            earlier = []

    if turns == "conversation" and case.get("turns") and category is None:
        profile = None  # the check failed: fail closed, as the route
    elif category in FOLLOW_UP_BLOCKING:
        profile = None
        result.update(path_score(case, Profile(), PathResult(trajectory=[], skills_covered=[], skills_missing=[]),
                                 by_title, k))
    else:
        planned_calls += 1
        pipeline = ProfilePipeline(llm)
        try:
            profile = extract_profile(text, llm, normalizer, pipeline, earlier)
        except (TypeError, KeyError, AttributeError):
            profile = None
        result["profile_errors"] = pipeline.last_errors

    if profile is not None:
        query = search_text(case, turns, earlier)
        offered = search_courses(profile.target_skills, profile.level, catalog, levels, use_rerank,
                                 learner_text=query)
        fit = catalogue_fit(profile.target_skills, offered, catalog, query, fit_mode)
        path = build_path(profile.current_skills, profile.target_skills, offered, builder, fit)
        result.update(path_score(case, profile, path, by_title, k))

    result.setdefault("profile_errors", [])
    result.update({
        "retries": float(max(llm.calls - max(planned_calls, 1), 0)),
        "llm_latency_s": llm.latency_ms / 1000,
        "total_latency_s": time.perf_counter() - start,
        "prompt_tokens": float(llm.prompt_tokens),
        "completion_tokens": float(llm.completion_tokens),
    })
    return result


def mean_or_none(values):
    values = [v for v in values if v is not None]
    return statistics.fmean(values) if values else None


def summarise(runs, cases, repeats, metrics=METRICS):
    """Per metric: mean over cases within each repeat, then mean and spread over repeats."""
    summary = {}
    for key, _, _ in metrics:
        per_repeat = [mean_or_none([runs[c["id"]][r].get(key) for c in cases]) for r in range(repeats)]
        per_repeat = [v for v in per_repeat if v is not None]
        if not per_repeat:
            summary[key] = None
            continue
        summary[key] = {
            "mean": statistics.fmean(per_repeat),
            "stdev": statistics.stdev(per_repeat) if len(per_repeat) > 1 else 0.0,
            "min": min(per_repeat), "max": max(per_repeat),
        }
    return summary


def fmt(v):
    return "-" if v is None else f"{v:.2f}"


def write_markdown(path, meta, summary, runs, cases, metrics=METRICS):
    lines = [f"# Eval run {meta['run_id']}", "",
             "| setting | value |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in meta.items() if k not in ("run_id", "metrics")]
    lines += ["", "## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)", "",
              "| metric | mean | stdev | min | max |", "|---|---|---|---|---|"]
    for key, label, _ in metrics:
        s = summary.get(key)
        lines.append(f"| {label} | " + (" | ".join(fmt(s[x]) for x in ("mean", "stdev", "min", "max"))
                                           if s else "- | - | - | -") + " |")
    followup = any("turns" in c for c in cases)
    extra_head, extra_rule = (" context recall | carryover | check acc |", "---|---|---|") if followup else ("", "")
    lines += ["", "## Per case (mean over repeats)", "",
              "| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |" + extra_head,
              "|---|---|---|---|---|---|---|---|---|" + extra_rule]
    for c in cases:
        rs = runs[c["id"]]
        m = {key: mean_or_none([r.get(key) for r in rs]) for key, _, _ in METRICS + FOLLOWUP_METRICS}
        extra = (f" {fmt(m['context_recall'])} | {fmt(m['carryover'])} | {fmt(m['check_correct'])} |"
                 if followup else "")
        lines.append(
            f"| {c['id']} | {c.get('kind', '')} | {fmt(m['valid'])} | "
            f"{fmt(m['cur_precision'])}/{fmt(m['cur_recall'])} | {fmt(m['tgt_precision'])}/{fmt(m['tgt_recall'])} | "
            f"{fmt(m['hit_at_k'])} | {fmt(m['path_precision'])} | {fmt(m['violations'])} | {fmt(m['path_len'])} |"
            + extra)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_client(args):
    if args.provider == "hosted":
        return HostedLLMClient(url=Config.HF_URL, token=Config.HF_TOKEN,
                               timeout=Config.LLM_TIMEOUT_SECONDS), HOSTED_MIN_INTERVAL_S
    host = args.ollama_host or Config.LLM_HOST
    port = args.ollama_port or Config.LLM_PORT
    return OllamaLLMClient(host=host, port=port, timeout=Config.LLM_TIMEOUT_SECONDS), 0.0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--provider", choices=["hosted", "ollama"], default=Config.LLM_PROVIDER)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--k", type=int, default=5, help="k for hit rate@k")
    parser.add_argument("--label", default="run")
    parser.add_argument("--cases", default=str(EVAL_DIR / "cases.jsonl"))
    parser.add_argument("--courses", default=str(EVAL_DIR / "data" / "courses_snapshot.json"))
    parser.add_argument("--limit", type=int, help="only the first N cases (for quick checks)")
    parser.add_argument("--order", choices=["created", "vector", "hybrid"], default="vector",
                        help="course order offered to the builder (Phase 2): snapshot order or nearest to the target skills")
    parser.add_argument("--query", choices=QUERY_MODES, default=Config.COURSE_QUERY,
                        help="vector query (F23): target skills only, or with the case description "
                             "(mean of the two embeddings, as COURSE_QUERY=mean; concat: one embedding)")
    parser.add_argument("--builder", choices=list(BUILDERS), default="chain-soft",
                        help="path builder: first fitting course; chain bridges locked courses via their prerequisites; max-cover takes the course covering most missing skills")
    parser.add_argument("--levels", choices=["off", "demote"], default="demote",
                        help="difficulty: move courses two levels from the predicted learner level to the end "
                             "(course levels from eval/data/course_levels.json, equal to the course_level table)")
    parser.add_argument("--rerank", action="store_true",
                        help="reorder the top of the course order with the cross-encoder (src/agent/course_rerank.py)")
    parser.add_argument("--catalogue-fit", choices=CATALOGUE_FIT_MODES, default=Config.CATALOGUE_FIT,
                        help="F24: empty path when the request lies outside the catalogue (as CATALOGUE_FIT)")
    parser.add_argument("--turns", choices=TURN_MODES, default="last",
                        help="follow-up suite (D42): last = the follow-up alone; prompt = earlier turns in the profile prompt "
                             "too; conversation = also course search on the whole conversation (D45)")
    parser.add_argument("--ollama-host", help="overrides LLM_HOST, e.g. http://localhost")
    parser.add_argument("--ollama-port", help="overrides LLM_PORT")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING, force=True)
    cases = [json.loads(line) for line in Path(args.cases).read_text(encoding="utf-8").splitlines() if line.strip()]
    cases = cases[:args.limit] if args.limit else cases
    courses = json.loads(Path(args.courses).read_text(encoding="utf-8"))
    by_title = {c["title"]: c for c in courses}
    course_rank = (course_ranks_from_labels(EVAL_DIR / "data" / "course_levels.json")
                   if args.levels == "demote" else None)
    catalog = SnapshotCatalog(courses, args.order, course_rank, query=args.query)

    client, min_interval = make_client(args)
    llm = MeteredLLM(client, min_interval)
    normalizer = SkillNormalizer()

    run_id = f"{datetime.now():%Y%m%d-%H%M}-{args.provider}-{args.label}"
    meta = {
        "run_id": run_id, "provider": args.provider, "model": client.model,
        "repeats": args.repeats, "k": args.k, "cases": len(cases),
        "cases_sha": file_sha(args.cases), "courses_sha": file_sha(args.courses),
        "git": git_commit(), "skill_match_threshold": SKILL_MATCH_THRESHOLD,
        "course_order": args.order, "builder": args.builder, "course_levels": args.levels,
        "rerank": args.rerank, "course_query": args.query, "catalogue_fit": args.catalogue_fit,
    }
    metrics = METRICS
    if any("turns" in c for c in cases):
        metrics = METRICS + FOLLOWUP_METRICS
        meta.update({"suite": "followup", "turns": args.turns, "metrics": metrics})
    print(f"Run {run_id}: {len(cases)} cases x {args.repeats} repeats", flush=True)

    runs = {c["id"]: [] for c in cases}
    for r in range(args.repeats):
        for c in cases:
            res = run_once(c, llm, normalizer, catalog, by_title, args.k, args.builder, args.levels,
                           args.rerank, args.catalogue_fit, args.turns)
            runs[c["id"]].append(res)
            print(f"  repeat {r + 1} {c['id']}: valid={res['valid']:.0f} "
                  f"path={len(res.get('output', {}).get('path', []))} "
                  f"llm={res['llm_latency_s']:.1f}s", flush=True)

    summary = summarise(runs, cases, args.repeats, metrics)
    out_dir = EVAL_DIR / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / f"{run_id}.json").write_text(
        json.dumps({"meta": meta, "summary": summary, "runs": runs}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    write_markdown(out_dir / f"{run_id}.md", meta, summary, runs, cases, metrics)
    print(f"Wrote eval/results/{run_id}.md and .json")


if __name__ == "__main__":
    sys.exit(main())
