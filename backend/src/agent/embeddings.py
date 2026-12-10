"""The one MiniLM sentence-embedding model shared by the skill normalizer and the path builder.

Before (F4, F12), every SkillNormalizer() loaded its own copy (once per /generate
request), and trajectory_builder loaded another copy at import. Now the model is
loaded once per process: by warm_up() at app startup, or on first use.

encode(texts, cache=True) caches results by the exact list of texts, so a call
that repeats on every request (the skills of each course, single prerequisite
skills) is not recomputed. The key is the whole list, not single strings,
because encoding in a batch can give slightly different floats than encoding
one string alone; a cache hit therefore returns exactly what the model would
return for that call. Per-request lists (the learner's skills) rarely repeat and
can be large, so callers pass cache=False for them: caching everything grew to
47 MB after 250 eval requests (measured 2026-12-10).
"""
import threading
from functools import lru_cache

from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
CACHE_SIZE = 4096  # course-side entries only: about 150 course skill lists plus single prerequisites

_model = None
_lock = threading.Lock()


def get_embedding_model():
    """Return the shared model, loading it on first use (thread-safe)."""
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                _model = SentenceTransformer(MODEL_NAME)
    return _model


def warm_up():
    """Load the model now, so the first request does not pay for it."""
    get_embedding_model()


@lru_cache(maxsize=CACHE_SIZE)
def _encode_tuple(texts):
    embeddings = get_embedding_model().encode(list(texts))
    embeddings.setflags(write=False)  # shared between callers: must not be changed in place
    return embeddings


def encode(texts, cache=True):
    """Embed a list of strings (one row per string); cached by the exact list unless cache=False."""
    if not cache:
        return get_embedding_model().encode(list(texts))
    return _encode_tuple(tuple(texts))
