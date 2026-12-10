"""Fill or refresh course_embedding for every course (Phase 2, D17).

Run from backend/ (reads DATABASE_URL from .env):
    python -m scripts.embed_courses           # dry run: counts only, no writes
    python -m scripts.embed_courses --apply   # write new and stale rows, one transaction

It lives outside src/ on purpose: `python -m src...` imports src.config before
this file could load .env, so DATABASE_URL would fall back to the default.

A row is stale when the course's embedded text (title, aim, skills) or the
model changed. Course create/edit routes refresh their own row; this command
is for the first fill and for repairs.
"""
import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")  # before src.config


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="write the rows (default: dry run)")
    args = parser.parse_args()

    from src import create_app, db
    from src.agent.course_vectors import course_text, embed, text_sha
    from src.agent.embeddings import MODEL_NAME
    from src.models import Course, CourseEmbedding

    app = create_app()
    with app.app_context():
        courses = Course.query.order_by(Course.id).all()
        stored = {row.course_id: row for row in CourseEmbedding.query.all()}
        todo, current = [], 0
        for course in courses:
            text = course_text(course.to_dict())
            row = stored.get(course.id)
            if row is not None and row.text_sha == text_sha(text) and row.model == MODEL_NAME:
                current += 1
            else:
                todo.append((course, text, row))
        new = sum(1 for _, _, row in todo if row is None)
        print(f"courses {len(courses)}: up to date {current}, new {new}, stale {len(todo) - new}")
        if not args.apply or not todo:
            print("dry run, nothing written" if not args.apply else "nothing to write")
            return 0

        vectors = embed([text for _, text, _ in todo])
        for (course, text, row), vec in zip(todo, vectors):
            if row is None:
                db.session.add(CourseEmbedding(course_id=course.id, model=MODEL_NAME,
                                               text_sha=text_sha(text), embedding=vec))
            else:
                row.model, row.text_sha, row.embedding = MODEL_NAME, text_sha(text), vec
        db.session.commit()
        print(f"wrote {len(todo)} rows; course_embedding now has {CourseEmbedding.query.count()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
