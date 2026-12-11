"""Draft a difficulty level for every course in the eval snapshot with the LLM (eval data only).

Each course is classified as beginner, intermediate or advanced from its
snapshot fields (title, organization, credits, aim, skills_gained,
prerequisite_skills), `--votes` times; the majority level is kept and the
agreement is recorded so unstable labels can be reviewed first. Nothing is
written to the database. Output: eval/data/course_levels.json
    python -m eval.label_course_levels --provider hosted [--votes 3] [--limit N]

The labels are drafts: the owner reviews them (docs/course-level-review.md)
before they score anything.
"""
import argparse
import collections
import json
import sys
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, ValidationError, field_validator

from eval.run_eval import EVAL_DIR, MeteredLLM, file_sha, make_client
from src.config import Config

LEVELS = ("beginner", "intermediate", "advanced")

PROMPT = """You classify university and professional courses by difficulty for a course recommender.

Levels:
- beginner: needs no prior knowledge of the subject; an introduction, fundamentals or basics course, or a course for newcomers to the field (for example pre-master or first-year material).
- intermediate: assumes the basics of the field (for example GIS fundamentals, basic programming or basic statistics) and builds on them; a typical core course of a master programme.
- advanced: assumes solid prior knowledge and practice in the subject; specialised methods, research-level topics, or a follow-up course (II, III) to another course.

Judge from what the course expects of its learners, not from how important it is. Use the prerequisites when given: a course with substantial prerequisites is rarely beginner.

Answer with JSON only, no other text:
{{"level": "beginner" | "intermediate" | "advanced", "reason": "<one short sentence>"}}

Course:
Title: {title}
Organization: {organization}
Credits: {credits}
Aim: {aim}
Skills gained: {skills}
Prerequisites: {prereqs}
"""


class LevelAnswer(BaseModel):
    level: str
    reason: str = ""

    @field_validator("level")
    @classmethod
    def _known(cls, v):
        v = v.strip().lower()
        if v not in LEVELS:
            raise ValueError(f"level must be one of {LEVELS}")
        return v


def parse(text):
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("no JSON object")
    return LevelAnswer.model_validate_json(text[start:end + 1])


def prompt_for(course):
    groups = [" AND ".join(g) for g in (course.get("prerequisite_skills") or []) if g]
    return PROMPT.format(
        title=course.get("title") or "",
        organization=course.get("organization") or "unknown",
        credits=course.get("credits") or "unknown",
        aim=(course.get("aim") or "").strip() or "not given",
        skills=", ".join(course.get("skills_gained") or []) or "not given",
        prereqs=" OR ".join(f"({g})" for g in groups) if groups else "none listed",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--provider", choices=["hosted", "ollama"], default=Config.LLM_PROVIDER)
    parser.add_argument("--votes", type=int, default=3)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--courses", default=str(EVAL_DIR / "data" / "courses_snapshot.json"))
    parser.add_argument("--out", default=str(EVAL_DIR / "data" / "course_levels.json"))
    parser.add_argument("--ollama-host")
    parser.add_argument("--ollama-port")
    args = parser.parse_args()

    courses = json.loads(Path(args.courses).read_text(encoding="utf-8"))
    courses = courses[:args.limit] if args.limit else courses
    client, min_interval = make_client(args)
    llm = MeteredLLM(client, min_interval)

    labels, failed = {}, 0
    for n, course in enumerate(courses, 1):
        votes, reasons = [], []
        for _ in range(args.votes):
            try:
                answer = parse(llm.generate(prompt_for(course)))
            except (ValidationError, ValueError) as e:
                failed += 1
                print(f"  {course['id']}: unparsable answer ({e.__class__.__name__})", file=sys.stderr)
                continue
            votes.append(answer.level)
            reasons.append(answer.reason)
        if not votes:
            continue
        counts = collections.Counter(votes)
        level, top = counts.most_common(1)[0]
        tied = sum(1 for c in counts.values() if c == top) > 1
        labels[str(course["id"])] = {
            "title": course.get("title"),
            "level": level,
            "votes": votes,
            "agreement": round(top / len(votes), 2),
            "tied": tied,
            "reason": reasons[votes.index(level)],
            "source": "llm",
        }
        print(f"[{n}/{len(courses)}] {course['id']} {level} {dict(counts)}", flush=True)

    meta = {
        "created": f"{datetime.now():%Y-%m-%d %H:%M}", "provider": args.provider, "model": client.model,
        "votes": args.votes, "courses_sha": file_sha(args.courses), "prompt_sha": file_sha(__file__),
        "unparsable_answers": failed, "reviewed": False,
    }
    Path(args.out).write_text(json.dumps({"meta": meta, "labels": labels}, indent=1, ensure_ascii=False),
                              encoding="utf-8", newline="\n")
    dist = collections.Counter(v["level"] for v in labels.values())
    unanimous = sum(1 for v in labels.values() if v["agreement"] == 1.0)
    print(f"labelled {len(labels)}/{len(courses)}: {dict(dist)}; unanimous {unanimous}; "
          f"unparsable answers {failed}; tokens {llm.prompt_tokens}+{llm.completion_tokens}")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
