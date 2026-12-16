import re
import numpy as np
from datetime import datetime

from src.agent.embeddings import encode
from sklearn.metrics.pairwise import cosine_similarity
from src.agent.tools.post_processor import is_course_code


# A prerequisite item naming part of a study programme ('m-geo core courses',
# 'ut ee module 8 - ...'), not a skill: soft_untaught never assumes it (it blocks
# as before), like a course reference.
PROGRAMME_REFERENCE = re.compile(r"\b(courses?|modules?|programmes?|programs?)\b", re.IGNORECASE)


def is_programme_reference(item: str) -> bool:
    return bool(PROGRAMME_REFERENCE.search(item))


def clean_for_embedding(skill: str) -> str:
    """
    Remove parenthetical examples from skill strings before embedding.
    """
    return re.sub(r'\s*\(.*?\)', '', skill).strip()


HOURS_PER_EC = 28


def credit_hours(credits: str | None) -> int | None:
    """
    Study hours from a catalogue credits text, at 28 hours per EC (F33).
    Reads the decimal comma ("2,5 EC" -> 70); None when no credits are listed
    ("" or None), so a missing value is not shown as 0 hours.
    """
    match = re.search(r"\d+(?:[.,]\d+)?", credits or "")
    if match is None:
        return None
    return round(float(match.group().replace(",", ".")) * HOURS_PER_EC)


def prereq_satisfied_check(prereq_group, user_skills, user_emb, threshold, course_titles=None,
                           assumed=frozenset()):
    """
    Checks if a single prerequisite group is satisfied.
    A group is satisfied if all its items are satisfied. Items in `assumed`
    (background no course teaches, soft_untaught) count as met.
    """
    for prereq_skill in prereq_group:
        if prereq_skill in assumed:
            continue
        # Detect whether this requirement refers to a course
        is_course_ref = is_course_code(prereq_skill) or (
            course_titles and prereq_skill.lower() in course_titles)

        # Courses as a requirement must match exactly
        if is_course_ref:
            if prereq_skill not in user_skills:
                return False
            continue

        # Generic skills use semantic similarity
        prereq_emb = encode(
            [prereq_skill]) if prereq_skill else None
        sim = cosine_similarity(prereq_emb, user_emb)[0]

        # If no user skill is similar enough, return False
        if sim.max() < threshold:
            return False

    return True


def build_trajectory(current_skills, target_skills, courses, threshold=0.75, coverage_threshold=0.65,
                     chain_prereqs=True, max_bridges=2, pick="first", soft_untaught=False):
    """
    Builds a recommended course trajectory from current_skills to target_skills.
    Returns:
        trajectory: list of dicts [{"title": ..., "skills_gained": [...]}, ...]
        insight: dict with:
            - "skills_covered": list of target skills achieved
            - "skills_missing": list of target skills not covered

    The builder walks `courses` in the given order and takes the first course whose
    prerequisites are met and that teaches a missing target skill. With
    chain_prereqs, a locked course that teaches a missing skill is taken too when at
    most max_bridges open courses teach its unmet prerequisites; those bridge
    courses come first in the path. Chaining is on by default since baseline-v8
    (2026-12-11); chain_prereqs=False gives the old first-fit builder.
    pick="max-cover" takes, among all eligible courses, the one that covers the
    most missing skills instead of the first (ties keep the given order).
    soft_untaught (build_path's default builder "chain-soft" since baseline-v13, D33): a prerequisite item
    that no offered course teaches (no course skill at `threshold` or more; not a
    course or programme reference) does not block; each path step then lists the items it
    assumed in "assumed_background".
    """

    # Academic_year for the url of the courses
    now = datetime.now()
    if now.month > 9:
        academic_year = now.year
    else:
        academic_year = now.year - 1

    # Initialize
    course_titles = {course["title"].lower() for course in courses}
    user_skills = list(current_skills)
    trajectory = []
    visited_courses = set()

    # Precompute embeddings for courses
    for course in courses:
        course["gained_emb"] = encode(course.get(
            "skills_gained", [])) if course.get("skills_gained", []) else None

    # Prerequisite items no offered course teaches (soft_untaught only)
    untaught = frozenset()
    if soft_untaught:
        taught = [c["gained_emb"] for c in courses if c.get("gained_emb") is not None and c["gained_emb"].size]
        taught_emb = np.vstack(taught) if taught else None
        items = sorted({item for c in courses for group in c.get("prerequisite_skills", []) or [] for item in group
                        if item and not (is_course_code(item) or item.lower() in course_titles
                                         or is_programme_reference(item))})
        if items and taught_emb is not None:
            # one similarity call for all items (one call per item cost about 0.17 s per request);
            # each item is still encoded alone, so its cached embedding is the one the checks use
            item_emb = np.vstack([encode([item]) for item in items])
            best = cosine_similarity(item_emb, taught_emb).max(axis=1)
            untaught = frozenset(item for item, sim in zip(items, best) if sim < threshold)
        else:
            untaught = frozenset(items)

    # Clean target skills to improve embedding quality
    target_skills_clean = [clean_for_embedding(
        s) for s in target_skills if target_skills]

    target_emb = encode(
        target_skills_clean, cache=False) if target_skills_clean else None
    user_emb = encode(user_skills, cache=False) if user_skills else None

    # Identify which target skills are not yet covered by user skills
    has_skills = len(user_skills) > 0 and len(target_skills_clean) > 0
    if has_skills:
        sim = cosine_similarity(target_emb, user_emb)
        missing_skills = [target_skills_clean[i] for i in range(
            len(target_skills_clean)) if sim[i].max() < coverage_threshold]
    else:
        missing_skills = target_skills_clean.copy()

    # Only compute embedding if there are missing skills
    missing_emb = encode(
        missing_skills, cache=False) if missing_skills else None

    def unlocked(course, skills, emb):
        """Any non-empty prerequisite group satisfied (no groups: always)."""
        groups = course.get("prerequisite_skills", [])
        if not groups:
            return True
        return any(group and prereq_satisfied_check(group, skills, emb, threshold, course_titles, untaught)
                   for group in groups)

    def find_bridges(locked):
        """Open, unvisited courses (in offered order) that teach the unmet items of one
        prerequisite group of `locked`, fewest first; None if no group can be bridged
        with at most max_bridges courses."""
        best = None
        for group in locked.get("prerequisite_skills", []):
            if not group:
                continue
            bridges = []
            for item in group:
                if not item or item in untaught:
                    continue
                is_course_ref = is_course_code(item) or item.lower() in course_titles
                if is_course_ref:
                    if item in user_skills:
                        continue
                    bridges = None  # a named course must be taken itself; not bridged
                    break
                item_emb = encode([item])
                if user_emb is not None and cosine_similarity(item_emb, user_emb)[0].max() >= threshold:
                    continue
                if any(cosine_similarity(item_emb, b["gained_emb"])[0].max() >= threshold for b in bridges):
                    continue
                found = None
                for cand in courses:
                    if (cand is locked or cand["title"] in visited_courses or cand.get("gained_emb") is None
                            or cand["gained_emb"].size == 0):
                        continue
                    if cosine_similarity(item_emb, cand["gained_emb"])[0].max() < threshold:
                        continue
                    if unlocked(cand, user_skills, user_emb):
                        found = cand
                        break
                if found is None:
                    bridges = None
                    break
                bridges.append(found)
            if bridges is None or len(bridges) > max_bridges:
                continue
            after = list(user_skills) + [s for b in bridges for s in b.get("skills_gained", [])
                                         if s not in user_skills]
            if not prereq_satisfied_check(group, after, encode(after, cache=False), threshold, course_titles,
                                          untaught):
                continue
            if best is None or len(bridges) < len(best):
                best = bridges
        return best

    def take(course, sim_matrix):
        """Append course to the path, learn its skills, recompute what is missing."""
        nonlocal user_emb, target_emb, missing_skills, missing_emb
        covered_missing_skills = [missing_skills[j] for i in range(len(course.get(
            "skills_gained", []))) for j in range(len(missing_skills)) if sim_matrix[i][j] >= coverage_threshold]
        covered_missing_skills = list(set(covered_missing_skills))
        skills_covered.extend(covered_missing_skills)

        step = {
            "title": course["title"],
            "description": course.get("content", ""),
            "aim": course.get("aim", ""),
            "skills_gained": course.get("skills_gained", []),
            "covered_skills": covered_missing_skills,
            "credits": course.get("credits"),
            "duration": credit_hours(course.get('credits')),
            "organization": course.get("organization"),
            # The course link travels as `uri`, the name the frontend's course model uses.
            "uri": course.get("url", f"https://utwente.osiris-student.nl/onderwijscatalogus/extern/cursus?cursuscode={course.get('course_code')}&collegejaar={academic_year}"),
            # title of the locked course a bridge step was taken for; None for other steps
            "unlocks": None,
        }
        if soft_untaught:
            step["assumed_background"] = sorted({item for group in course.get("prerequisite_skills", []) or []
                                                 for item in group if item in untaught})
        trajectory.append(step)
        visited_courses.add(course["title"])

        # Update user skills
        for skill in course.get("skills_gained", []):
            if skill not in user_skills:
                user_skills.append(skill)

        # Recompute embeddings after skill update
        user_emb = encode(
            user_skills, cache=False) if user_skills else None
        target_emb = encode(
            target_skills_clean, cache=False) if target_skills_clean else None

        # Recalculate missing skills
        has_skills = len(user_skills) > 0 and len(
            target_skills_clean) > 0
        if has_skills:
            sim = cosine_similarity(target_emb, user_emb)
            missing_skills = [target_skills_clean[i] for i in range(
                len(target_skills_clean)) if sim[i].max() < coverage_threshold]
        else:
            missing_skills = target_skills_clean.copy()

        missing_emb = encode(
            missing_skills, cache=False) if missing_skills else None

    def missing_sim(course):
        """Similarity of the course's skills to the missing skills, or None if it teaches none."""
        gained_emb = course.get("gained_emb")
        if gained_emb is None or gained_emb.size == 0 or len(missing_skills) == 0:
            return None
        sim_matrix = cosine_similarity(gained_emb, missing_emb)
        return sim_matrix if np.any(sim_matrix >= coverage_threshold) else None

    # Main loop: keep adding courses as long as there are missing skills
    skills_covered = []
    progress = True
    while missing_skills and progress:
        progress = False
        chosen, chosen_count = None, 0
        for course in courses:
            if course["title"] in visited_courses:
                continue

            bridges = []
            if not unlocked(course, user_skills, user_emb):
                # Prerequisite chaining (default): bridge a relevant locked course
                if not chain_prereqs or missing_sim(course) is None:
                    continue
                bridges = find_bridges(course)
                if not bridges:
                    continue

            sim_matrix = missing_sim(course)
            if sim_matrix is None:
                continue

            if pick == "first":
                chosen = (course, bridges, sim_matrix)
                break
            # pick == "max-cover": most missing skills covered; ties keep the offered order
            count = int(np.any(sim_matrix >= coverage_threshold, axis=0).sum())
            if count > chosen_count:
                chosen, chosen_count = (course, bridges, sim_matrix), count

        if chosen is None:
            break
        course, bridges, sim_matrix = chosen
        first_bridge = len(trajectory)
        for bridge in bridges:
            gained = bridge["gained_emb"]
            take(bridge, cosine_similarity(gained, missing_emb) if missing_skills else
                 np.zeros((gained.shape[0], 0)))
        if bridges:
            sim_matrix = missing_sim(course)
        if sim_matrix is not None:
            take(course, sim_matrix)
            # bridges point at the course they unlock, only when that course is in the path
            # (it is left out when the bridges already cover its missing skills)
            for step in trajectory[first_bridge:-1]:
                step["unlocks"] = course["title"]
        progress = True  # one course (with its bridges) per iteration

    # Build insight
    target_emb = encode(
        target_skills_clean, cache=False) if target_skills_clean else None
    has_skills = len(user_skills) > 0 and len(target_skills_clean) > 0
    if has_skills:
        user_emb_final = encode(
            user_skills, cache=False) if user_skills else None
        sim_matrix = cosine_similarity(target_emb, user_emb_final)
        skills_missing = [target_skills_clean[i] for i in range(
            len(target_skills_clean)) if max(sim_matrix[i]) < coverage_threshold]
    else:
        skills_missing = target_skills_clean.copy()

    insight = {
        "skills_covered": skills_covered,
        "skills_missing": skills_missing
    }

    return trajectory, insight
