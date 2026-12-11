"""Fill course_level from the owner-reviewed eval labels (D21).

Run from backend/ (reads DATABASE_URL from .env):
    python -m scripts.load_course_levels           # dry run: what would be written
    python -m scripts.load_course_levels --apply   # write, one transaction

A label is only used when the live course still has the fields it was judged
from: the level text (title, organization, credits, aim, skills,
prerequisites) of the live row must equal that of the eval snapshot row.
Courses that changed or are not in the snapshot are reported and skipped.
Existing rows are updated only when the level or the text changed.
"""
import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

BACKEND = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND / ".env")  # before src.config

SOURCE = "llm-reviewed"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="write the rows (default: dry run)")
    parser.add_argument("--labels", default=str(BACKEND / "eval" / "data" / "course_levels.json"))
    parser.add_argument("--snapshot", default=str(BACKEND / "eval" / "data" / "courses_snapshot.json"))
    args = parser.parse_args()

    labels_file = json.loads(Path(args.labels).read_text(encoding="utf-8"))
    if not labels_file["meta"].get("reviewed"):
        print("labels are not marked reviewed; refusing", file=sys.stderr)
        return 2
    labels = labels_file["labels"]
    snapshot = {c["id"]: c for c in json.loads(Path(args.snapshot).read_text(encoding="utf-8"))}

    from src import create_app, db
    from src.agent.course_levels import level_sha
    from src.models import Course, CourseLevel

    app = create_app()
    with app.app_context():
        courses = Course.query.order_by(Course.id).all()
        stored = {row.course_id: row for row in CourseLevel.query.all()}
        todo, current, changed, unlabelled = [], 0, [], []
        for course in courses:
            label = labels.get(str(course.id))
            snap = snapshot.get(course.id)
            if label is None or snap is None:
                unlabelled.append(course.id)
                continue
            sha = level_sha(course.to_dict())
            if sha != level_sha(snap):
                changed.append(course.id)
                continue
            row = stored.get(course.id)
            if row is not None and row.level == label["level"] and row.text_sha == sha:
                current += 1
            else:
                todo.append((course.id, label["level"], sha, row))
        new = sum(1 for *_, row in todo if row is None)
        print(f"courses {len(courses)}: up to date {current}, new {new}, update {len(todo) - new}, "
              f"changed since labelling (skipped) {len(changed)} {changed}, "
              f"without a label (skipped) {len(unlabelled)} {unlabelled}")
        if not args.apply or not todo:
            print("dry run, nothing written" if not args.apply else "nothing to write")
            return 0

        for course_id, level, sha, row in todo:
            if row is None:
                db.session.add(CourseLevel(course_id=course_id, level=level, source=SOURCE, text_sha=sha))
            else:
                row.level, row.source, row.text_sha = level, SOURCE, sha
        db.session.commit()
        print(f"wrote {len(todo)} rows; course_level now has {CourseLevel.query.count()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
