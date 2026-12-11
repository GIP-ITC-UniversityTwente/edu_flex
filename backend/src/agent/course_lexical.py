"""Trigram (pg_trgm) matching and hybrid course order (Phase 2, hybrid search).

The vector order (course_vectors) finds courses whose meaning is close to the
target skills, but can miss exact terms (tool names, acronyms such as "QGIS" or
"SAR"). The lexical score adds those back:

    lexical(course) = sum over target skills of the best pg_trgm similarity
                      between that skill and the course title or any of its
                      skills_gained, counting only matches >= MIN_SIMILARITY.

The hybrid order fuses the vector rank and the lexical rank with reciprocal rank
fusion (RRF): score = 1/(RRF_K + vector rank) + 1/(RRF_K + lexical rank), the
lexical term only for courses with a lexical score above 0. Ties keep the vector
order. trigrams()/similarity() follow pg_trgm 1.6 with its default build
(lower-case, words of letters and digits, each padded "  word ", set of
3-character pieces; similarity = shared / (|a| + |b| - shared)), so the eval's
Python order can be checked against the database.
"""

MIN_SIMILARITY = 0.3  # pg_trgm's default similarity_threshold (the % operator)
RRF_K = 60            # usual RRF constant


def trigrams(text):
    """The set of trigrams pg_trgm extracts from text."""
    words, word = [], []
    for ch in (text or "").lower():
        if ch.isalnum():
            word.append(ch)
        elif word:
            words.append("".join(word))
            word = []
    if word:
        words.append("".join(word))
    out = set()
    for w in words:
        padded = "  " + w + " "
        out.update(padded[i:i + 3] for i in range(len(padded) - 2))
    return out


def similarity(a, b):
    """pg_trgm similarity(a, b): shared trigrams over all distinct trigrams."""
    ta, tb = trigrams(a), trigrams(b)
    if not ta or not tb:
        return 0.0
    shared = len(ta & tb)
    return shared / (len(ta) + len(tb) - shared)


def course_phrases(course):
    """The short texts a target skill is compared with: title and skills_gained."""
    phrases = [course.get("title") or ""] + list(course.get("skills_gained") or [])
    return [p.strip() for p in phrases if p and p.strip()]


def lexical_score(course, target_skills):
    phrases = [trigrams(p) for p in course_phrases(course)]
    total = 0.0
    for skill in target_skills or []:
        ts = trigrams(skill)
        if not ts or not phrases:
            continue
        best = max((len(ts & tp) / (len(ts) + len(tp) - len(ts & tp)) if tp else 0.0) for tp in phrases)
        if best >= MIN_SIMILARITY:
            total += best
    return total


def hybrid_order(vector_ordered, target_skills, k=RRF_K):
    """Re-rank a vector-ordered course list with the lexical score (RRF)."""
    scores = [lexical_score(c, target_skills) for c in vector_ordered]
    lex_rank = {}
    matched = sorted((i for i, s in enumerate(scores) if s > 0), key=lambda i: (-scores[i], i))
    for rank, i in enumerate(matched, start=1):
        lex_rank[i] = rank

    def key(i):
        rrf = 1.0 / (k + i + 1)
        if i in lex_rank:
            rrf += 1.0 / (k + lex_rank[i])
        return (-rrf, i)

    return [vector_ordered[i] for i in sorted(range(len(vector_ordered)), key=key)]
