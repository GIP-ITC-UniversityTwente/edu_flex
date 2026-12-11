"""Cross-encoder reranking of the top of the vector course order (Phase 2, reranker).

The vector order compares one embedding of the target with one embedding of
each course. A cross-encoder reads the target and the course text together and
scores the pair, which can judge relevance better. It scores the whole target
("Skills: a, b, ...", as the vector query) against the whole course text
(title, aim, skills, as the course vectors), never skill by skill: per-skill
scores favoured broad courses twice (D19, max-cover).

Only the first TOP_K courses of the vector order are reordered (best score
first, ties keep the vector order); the rest stay where they are. The model is
loaded once per process on first use.
"""
import threading

import numpy as np

from src.agent.course_vectors import course_text, query_text

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
TOP_K = 30

_model = None
_lock = threading.Lock()


def get_reranker():
    """Return the shared cross-encoder, loading it on first use (thread-safe)."""
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                from sentence_transformers import CrossEncoder
                _model = CrossEncoder(MODEL_NAME)
    return _model


def rerank(courses, target_skills, top_k=TOP_K, scorer=None):
    """courses (in vector order) with the first top_k reordered by cross-encoder score.

    scorer(pairs) -> scores is for tests; by default the shared model predicts."""
    query = query_text(target_skills)
    head, tail = list(courses[:top_k]), list(courses[top_k:])
    if not query or len(head) < 2:
        return list(courses)
    pairs = [(query, course_text(c)) for c in head]
    scores = np.asarray((scorer or get_reranker().predict)(pairs), dtype=float)
    order = sorted(range(len(head)), key=lambda i: (-scores[i], i))
    return [head[i] for i in order] + tail
