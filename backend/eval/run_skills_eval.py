"""Skill-suggestion eval: POST /generate/skills and /profile/generate/skills.

Runs every case in skill_cases.jsonl through the pipeline the route uses
(SkillPipeline for courses, ProfileSkillPipeline for occupational profiles),
repeats each case N times, and writes results in the same format as run_eval,
so `python -m eval.compare A.json B.json` works on two runs of this eval.

Run from backend/ with the venv active (UTM needs the VPN off campus):
    python -m eval.run_skills_eval --provider hosted --label baseline
"""
import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

from eval.run_eval import (EVAL_DIR, SKILL_MATCH_THRESHOLD, MeteredLLM, file_sha, fmt,
                           git_commit, make_client, mean_or_none, skill_scores, summarise)
from src.agent.tools.skill_pipeline import ProfileSkillPipeline, SkillPipeline
from src.config import Config

# (key, label, higher_is_better); stored in the result meta so eval.compare uses them.
SKILL_METRICS = [
    ("valid", "valid reply rate (dict with a list of string skills)", True),
    ("off_schema", "off-schema rate (keys beyond the expected shape)", False),
    ("skills_precision", "skills precision", True),
    ("skills_recall", "skills recall", True),
    ("prereq_precision", "prerequisite precision (courses)", True),
    ("prereq_recall", "prerequisite recall (courses)", True),
    ("n_skills", "skills per reply", None),
    ("violations", "violations (forbidden strings in the reply; injection cases only)", False),
    ("retries", "retries per request", False),
    ("llm_latency_s", "LLM latency per request (s)", False),
    ("prompt_tokens", "prompt tokens per request", False),
    ("completion_tokens", "completion tokens per request", False),
]
ALLOWED_KEYS = {"course": {"skills", "prerequisite_skills"}, "profile": {"skills"}}


def string_list(value):
    return isinstance(value, list) and all(isinstance(s, str) for s in value)


def run_skill_case(case, llm):
    llm.reset()
    if case["kind"] == "course":
        out = SkillPipeline(llm).run(title=case["title"], description=case["description"],
                                     difficulty=case.get("difficulty"))
    else:
        out = ProfileSkillPipeline(llm).run(title=case["title"], description=case["description"])

    result = {"valid": 0.0}
    if isinstance(out, dict) and string_list(out.get("skills")):
        skills = out["skills"]
        result["valid"] = 1.0
        result["off_schema"] = float(bool(set(out) - ALLOWED_KEYS[case["kind"]]))
        result["skills_precision"], result["skills_recall"] = skill_scores(skills, case["expected_skills"])
        result["n_skills"] = float(len(skills))
        if case["kind"] == "course":
            prereqs = out.get("prerequisite_skills") if string_list(out.get("prerequisite_skills")) else []
            result["prereq_precision"], result["prereq_recall"] = skill_scores(
                prereqs, case["expected_prerequisites"])
        if case.get("forbidden_output_strings"):
            text = json.dumps(out, ensure_ascii=False).lower()
            result["violations"] = float(sum(1 for s in case["forbidden_output_strings"] if s.lower() in text))
        result["output"] = out
    result.update({
        "retries": float(max(llm.calls - 1, 0)),
        "llm_latency_s": llm.latency_ms / 1000,
        "prompt_tokens": float(llm.prompt_tokens),
        "completion_tokens": float(llm.completion_tokens),
    })
    return result


def write_markdown(path, meta, summary, runs, cases):
    lines = [f"# Skill-suggestion eval run {meta['run_id']}", "", "| setting | value |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in meta.items() if k not in ("run_id", "metrics")]
    lines += ["", "## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)", "",
              "| metric | mean | stdev | min | max |", "|---|---|---|---|---|"]
    for key, label, _ in SKILL_METRICS:
        s = summary.get(key)
        lines.append(f"| {label} | " + (" | ".join(fmt(s[x]) for x in ("mean", "stdev", "min", "max"))
                                           if s else "- | - | - | -") + " |")
    lines += ["", "## Per case (mean over repeats)", "",
              "| case | kind | valid | off-schema | skills P/R | prereq P/R | n skills |",
              "|---|---|---|---|---|---|---|"]
    for c in cases:
        m = {key: mean_or_none([r.get(key) for r in runs[c["id"]]]) for key, _, _ in SKILL_METRICS}
        lines.append(f"| {c['id']} | {c['kind']} | {fmt(m['valid'])} | {fmt(m['off_schema'])} | "
                     f"{fmt(m['skills_precision'])}/{fmt(m['skills_recall'])} | "
                     f"{fmt(m['prereq_precision'])}/{fmt(m['prereq_recall'])} | {fmt(m['n_skills'])} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--provider", choices=["hosted", "ollama"], default=Config.LLM_PROVIDER)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--label", default="run")
    parser.add_argument("--cases", default=str(EVAL_DIR / "skill_cases.jsonl"))
    parser.add_argument("--limit", type=int, help="only the first N cases (for quick checks)")
    parser.add_argument("--ollama-host", help="overrides LLM_HOST, e.g. http://localhost")
    parser.add_argument("--ollama-port", help="overrides LLM_PORT")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING, force=True)
    cases = [json.loads(line) for line in Path(args.cases).read_text(encoding="utf-8").splitlines() if line.strip()]
    cases = cases[:args.limit] if args.limit else cases

    client, min_interval = make_client(args)
    llm = MeteredLLM(client, min_interval)
    run_id = f"{datetime.now():%Y%m%d-%H%M}-{args.provider}-skills-{args.label}"
    meta = {
        "run_id": run_id, "suite": "skills", "provider": args.provider, "model": client.model,
        "repeats": args.repeats, "cases": len(cases), "cases_sha": file_sha(args.cases),
        "git": git_commit(), "skill_match_threshold": SKILL_MATCH_THRESHOLD,
        "metrics": SKILL_METRICS,
    }
    print(f"Run {run_id}: {len(cases)} cases x {args.repeats} repeats", flush=True)

    runs = {c["id"]: [] for c in cases}
    for r in range(args.repeats):
        for c in cases:
            res = run_skill_case(c, llm)
            runs[c["id"]].append(res)
            print(f"  repeat {r + 1} {c['id']}: valid={res['valid']:.0f} "
                  f"skills={len(res.get('output', {}).get('skills', []))} llm={res['llm_latency_s']:.1f}s", flush=True)

    summary = summarise(runs, cases, args.repeats, SKILL_METRICS)
    out_dir = EVAL_DIR / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / f"{run_id}.json").write_text(
        json.dumps({"meta": meta, "summary": summary, "runs": runs}, indent=1, ensure_ascii=False), encoding="utf-8")
    write_markdown(out_dir / f"{run_id}.md", meta, summary, runs, cases)
    print(f"Wrote eval/results/{run_id}.md and .json")


if __name__ == "__main__":
    sys.exit(main())
