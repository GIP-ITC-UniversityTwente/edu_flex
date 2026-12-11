"""Course embeddings and vector ordering for the path builder (Phase 2, D17).

Each course is embedded once from its title, aim and skills_gained
(course_text) with the shared MiniLM model and stored in the course_embedding
table (pgvector). For /generate, courses are ordered by cosine distance between
their vector and the query vector (query_vector), nearest first. The greedy
builder then walks that order instead of creation order (F3).

The query (COURSE_QUERY, F23): "mean" (default since baseline-v10) is the
normalised mean of the target-skills embedding (query_text) and the learner's
own description; "skills" is the target skills alone (the order up to
baseline-v9). "concat" (one embedding of both texts) is eval-only. Without
learner text, every mode falls back to the skills alone. MiniLM reads only the
first 256 word pieces of the description.

Two implementations of the same order:
- ordered_courses_sql(): the route, one pgvector query (`<=>`, cosine distance).
- order_by_similarity(): the eval, in Python on the frozen course snapshot.
eval/check_vector_order.py checks that both give the same order.
Courses without a vector (new, or not yet backfilled) come last, in creation order.

Only courses the requester may see are offered (F22): public courses, plus a
logged-in user's own private ones (the rule of GET /courses; visible_courses).
"""
import hashlib

import numpy as np

from src.agent.embeddings import MODEL_NAME, get_embedding_model

DIM = 384  # all-MiniLM-L6-v2


def course_text(course):
    """The text a course is embedded from: title, aim, skills (empty parts skipped)."""
    parts = [(course.get("title") or "").strip(), (course.get("aim") or "").strip()]
    skills = [s.strip() for s in (course.get("skills_gained") or []) if s and s.strip()]
    if skills:
        parts.append("Skills: " + ", ".join(skills))
    return "\n".join(p for p in parts if p)


def text_sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def query_text(target_skills):
    """The text a learner's target is embedded from, in the same 'Skills:' form."""
    skills = [s.strip() for s in target_skills or [] if s and s.strip()]
    return "Skills: " + ", ".join(skills) if skills else ""


QUERY_MODES = ("skills", "mean", "concat")


def query_vector(target_skills, learner_text=None, mode="skills"):
    """Unit query vector for the course order, or None without target skills."""
    if mode not in QUERY_MODES:
        raise ValueError(f"mode must be one of {QUERY_MODES}, not {mode!r}")
    skills = query_text(target_skills)
    if not skills:
        return None
    learner_text = (learner_text or "").strip()
    if mode == "skills" or not learner_text:
        return embed([skills])[0]
    if mode == "concat":
        return embed([skills + "\n" + learner_text])[0]
    both = embed([skills, learner_text])
    v = both[0] + both[1]
    return v / (np.linalg.norm(v) or 1.0)


def embed(texts):
    """Unit-length float32 vectors, one row per text (uncached: callers store them)."""
    return get_embedding_model().encode(list(texts), normalize_embeddings=True).astype(np.float32)


def order_by_similarity(courses, query_vec, vectors):
    """Courses sorted by cosine similarity to query_vec, highest first.

    vectors maps course id -> unit vector. Ties and courses without a vector keep
    their input order (the input is in creation order), so the result is stable.
    """
    q = np.asarray(query_vec, dtype=np.float32)
    q = q / (np.linalg.norm(q) or 1.0)

    def key(item):
        index, course = item
        vec = vectors.get(course.get("id"))
        if vec is None:
            return (1, 0.0, index)
        return (0, -float(np.dot(vec, q)), index)

    return [course for _, course in sorted(enumerate(courses), key=key)]


def snapshot_vectors(courses):
    """Vectors for snapshot courses, computed the same way as the stored ones."""
    vecs = embed([course_text(c) for c in courses])
    return {c["id"]: v for c, v in zip(courses, vecs)}


def visible_courses(user_id=None):
    """SQL condition for the courses a requester may be offered (F22): public ones,
    plus the user's own when logged in. A NULL is_public counts as private."""
    from src.models import Course

    public = Course.is_public.is_(True)
    return public | (Course.user_id == user_id) if user_id else public


def ordered_courses_sql(target_skills, learner_text=None, mode="skills", user_id=None):
    """Course rows (dicts) for /generate, nearest to the query vector first (pgvector),
    limited to the courses the user may see (visible_courses)."""
    from sqlalchemy import and_

    from src import db
    from src.models import Course, CourseEmbedding

    q = query_vector(target_skills, learner_text, mode)
    if q is None:
        rows = (Course.query.filter(visible_courses(user_id))
                .order_by(Course.created_at.asc(), Course.id.asc()).all())
        return [c.to_dict() for c in rows]

    distance = CourseEmbedding.embedding.cosine_distance(q)
    rows = (db.session.query(Course)
            .outerjoin(CourseEmbedding, and_(CourseEmbedding.course_id == Course.id,
                                             CourseEmbedding.model == MODEL_NAME))
            .filter(visible_courses(user_id))
            .order_by(distance.asc().nulls_last(), Course.created_at.asc(), Course.id.asc())
            .all())
    return [c.to_dict() for c in rows]


def best_similarity_sql(target_skills, learner_text=None, mode="skills", user_id=None):
    """Cosine similarity of the query vector to the nearest course the user may see
    (pgvector), or None without target skills or stored vectors (F24)."""
    from sqlalchemy import and_, func

    from src import db
    from src.models import Course, CourseEmbedding

    q = query_vector(target_skills, learner_text, mode)
    if q is None:
        return None
    distance = CourseEmbedding.embedding.cosine_distance(q)
    nearest = (db.session.query(func.min(distance))
               .select_from(Course)
               .join(CourseEmbedding, and_(CourseEmbedding.course_id == Course.id,
                                           CourseEmbedding.model == MODEL_NAME))
               .filter(visible_courses(user_id))
               .scalar())
    return None if nearest is None else 1.0 - float(nearest)


def refresh_course_embedding(course):
    """Insert or update the stored vector of one Course row if its text or model changed.

    Returns True when a row was written. The caller commits.
    """
    from src import db
    from src.models import CourseEmbedding

    text = course_text(course.to_dict())
    sha = text_sha(text)
    row = db.session.get(CourseEmbedding, course.id)
    if row is not None and row.text_sha == sha and row.model == MODEL_NAME:
        return False
    vec = embed([text])[0]
    if row is None:
        db.session.add(CourseEmbedding(course_id=course.id, model=MODEL_NAME,
                                       text_sha=sha, embedding=vec))
    else:
        row.model, row.text_sha, row.embedding = MODEL_NAME, sha, vec
    return True
