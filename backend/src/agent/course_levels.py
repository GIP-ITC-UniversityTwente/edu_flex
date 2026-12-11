"""Course difficulty levels for level-aware selection (D21).

Courses two levels away from the learner (an advanced course for a beginner, a
beginner course for an advanced learner) are moved after all other courses, so
the builder uses them only when no other course teaches a missing skill
("demote"; measured in docs/evaluation.md, Difficulty). The learner's level
comes from the profile (`level` in PROFILE_PROMPT); course levels from the
course_level table, filled from the owner-reviewed labels by
scripts/load_course_levels.py and, for new or edited courses, from the level
the author picks in the course form (set_author_level). The eval applies the same rule
(eval/score_levels.py imports it).
"""
import hashlib

RANK = {"beginner": 0, "intermediate": 1, "advanced": 2}


def level_text(course):
    """The course fields a level is judged from, as one text (for staleness checks)."""
    groups = [" AND ".join(g) for g in (course.get("prerequisite_skills") or []) if g]
    return "\n".join([
        (course.get("title") or "").strip(),
        (course.get("organization") or "").strip(),
        (course.get("credits") or "").strip(),
        (course.get("aim") or "").strip(),
        ", ".join(course.get("skills_gained") or []),
        " OR ".join(f"({g})" for g in groups),
    ])


def level_sha(course):
    return hashlib.sha256(level_text(course).encode("utf-8")).hexdigest()


def level_filter(courses, learner, course_rank, mode="demote"):
    """Handle courses two levels away from the learner.

    mode "demote" moves them after all other courses, "drop" removes them; both
    keep the order within each group. learner is a rank (0-2) or None;
    course_rank maps course id (str) -> rank. Unlabelled courses and learners
    without a level are left as they are."""
    if learner is None:
        return courses
    far = [abs(course_rank.get(str(c.get("id")), learner) - learner) >= 2 for c in courses]
    near = [c for c, f in zip(courses, far) if not f]
    if mode == "drop":
        return near
    return near + [c for c, f in zip(courses, far) if f]


def stored_course_ranks():
    """course id (str) -> rank from the course_level table."""
    from src.models import CourseLevel
    return {str(row.course_id): RANK[row.level] for row in CourseLevel.query.all()}


AUTHOR_SOURCE = "author"


def as_level(difficulty):
    """The level an author chose in the course form, or None for anything else
    ("unknown", missing, not a string)."""
    if not isinstance(difficulty, str):
        return None
    level = difficulty.strip().lower()
    return level if level in RANK else None


def set_author_level(course, difficulty):
    """Store the level the author chose for a Course row in course_level.

    Only beginner, intermediate and advanced count. Anything else keeps what is
    stored, so saving a course without touching the select does not wipe a
    reviewed level. A row that already has this level is left alone and keeps
    its source. Returns True when a row was written; the caller commits.
    """
    level = as_level(difficulty)
    if level is None:
        return False
    from src import db
    from src.models import CourseLevel

    row = db.session.get(CourseLevel, course.id)
    if row is not None and row.level == level:
        return False
    sha = level_sha(course.to_dict())
    if row is None:
        db.session.add(CourseLevel(course_id=course.id, level=level,
                                   source=AUTHOR_SOURCE, text_sha=sha))
    else:
        row.level, row.source, row.text_sha = level, AUTHOR_SOURCE, sha
    return True


def course_difficulties(course_ids):
    """course id (int) -> stored level for the given ids, in one query."""
    from src.models import CourseLevel
    ids = list(course_ids)
    if not ids:
        return {}
    rows = CourseLevel.query.filter(CourseLevel.course_id.in_(ids)).all()
    return {row.course_id: row.level for row in rows}
