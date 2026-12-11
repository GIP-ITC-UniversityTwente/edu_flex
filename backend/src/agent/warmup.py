"""Per-worker warm-up of the course encoding cache (F12).

The builder encodes each course's skills_gained and each single prerequisite
skill through the cached encode(); in a fresh process the first /generate pays
for all of them (measured 2026-12-11: first path build 3.5 s, then 0.5 s).
warm_course_encodings() makes exactly those calls once, so the cache is full
before the first request.

It needs the database and runs model inference, so it must run in each worker
after the fork, never in the Gunicorn master (see gunicorn.conf.py, which runs it
in a background thread so the worker serves meanwhile). Under the
Flask dev server nothing calls it; the first request warms the cache as before.
"""
import logging
import time

from src.agent.embeddings import encode
from src.agent.tools.post_processor import is_course_code

logger = logging.getLogger(__name__)


def warm_course_encodings():
    """Encode every course's skill list and single prerequisite skills (cached).

    Returns the number of encode() calls made. Course references in
    prerequisites are skipped, as the builder compares those by exact match.
    Needs an application context."""
    from src.models import Course
    from src import db

    courses = Course.query.with_entities(Course.title, Course.skills_gained,
                                         Course.prerequisite_skills).all()
    titles = {(t or "").lower() for t, _, _ in courses}
    calls = 0
    for _, skills, groups in courses:
        if skills:
            encode(skills)
            calls += 1
        for group in groups or []:
            for item in group or []:
                if not item or is_course_code(item) or item.lower() in titles:
                    continue
                encode([item])
                calls += 1
    db.session.remove()
    return calls


def warm_worker(app):
    """Gunicorn hook body: warm the cache in this worker; never fail the worker."""
    start = time.perf_counter()
    try:
        with app.app_context():
            calls = warm_course_encodings()
        logger.info("course encodings warmed: %d calls in %.1f s", calls, time.perf_counter() - start)
    except Exception as e:  # a cold cache is slower, not broken
        logger.warning("course encoding warm-up failed, first request will be slower: %s", e)
