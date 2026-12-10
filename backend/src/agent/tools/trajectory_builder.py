import re
import numpy as np
from datetime import datetime

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from src.agent.tools.post_processor import is_course_code

# initialize embedding model once
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def clean_for_embedding(skill: str) -> str:
    """
    Remove parenthetical examples from skill strings before embedding.
    """
    return re.sub(r'\s*\(.*?\)', '', skill).strip()


def extract_numeric(text: str) -> int:
    integers = [int(n) for n in re.findall(r"\d+", text)]
    if len(integers) > 0:
        return integers[0]
    return 0


def prereq_satisfied_check(prereq_group, user_skills, user_emb, threshold, course_titles=None):
    """
    Checks if a single prerequisite group is satisfied.
    A group is satisfied if all its items are satisfied.
    """
    for prereq_skill in prereq_group:
        # Detect whether this requirement refers to a course
        is_course_ref = is_course_code(prereq_skill) or (
            course_titles and prereq_skill.lower() in course_titles)

        # Courses as a requirement must match exactly
        if is_course_ref:
            if prereq_skill not in user_skills:
                return False
            continue

        # Generic skills use semantic similarity
        prereq_emb = embedding_model.encode(
            [prereq_skill]) if prereq_skill else None
        sim = cosine_similarity(prereq_emb, user_emb)[0]

        # If no user skill is similar enough, return False
        if sim.max() < threshold:
            return False

    return True


def build_trajectory(current_skills, target_skills, courses, threshold=0.75, coverage_threshold=0.65):
    """
    Builds a recommended course trajectory from current_skills to target_skills.
    Returns:
        trajectory: list of dicts [{"title": ..., "skills_gained": [...]}, ...]
        insight: dict with:
            - "skills_covered": list of target skills achieved
            - "skills_missing": list of target skills not covered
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
        course["gained_emb"] = embedding_model.encode(course.get(
            "skills_gained", [])) if course.get("skills_gained", []) else None

    # Clean target skills to improve embedding quality
    target_skills_clean = [clean_for_embedding(
        s) for s in target_skills if target_skills]

    target_emb = embedding_model.encode(
        target_skills_clean) if target_skills_clean else None
    user_emb = embedding_model.encode(user_skills) if user_skills else None

    # Identify which target skills are not yet covered by user skills
    has_skills = len(user_skills) > 0 and len(target_skills_clean) > 0
    if has_skills:
        sim = cosine_similarity(target_emb, user_emb)
        missing_skills = [target_skills_clean[i] for i in range(
            len(target_skills_clean)) if sim[i].max() < coverage_threshold]
    else:
        missing_skills = target_skills_clean.copy()

    # Only compute embedding if there are missing skills
    missing_emb = embedding_model.encode(
        missing_skills) if missing_skills else None

    # Main loop: keep adding courses as long as there are missing skills
    skills_covered = []
    progress = True
    while missing_skills and progress:
        progress = False
        for course in courses:
            course_id = course["title"]
            if course_id in visited_courses:
                continue

            # Check if prerequisites for this course are satisfied
            prereq_groups_raw = course.get("prerequisite_skills", [])
            if not prereq_groups_raw:
                prereq_satisfied = True
            else:
                prereq_satisfied = False

                # Any group satisfied is enough
                for group in prereq_groups_raw:
                    if not group:
                        continue
                    if prereq_satisfied_check(group, user_skills, user_emb, threshold, course_titles):
                        prereq_satisfied = True
                        break

            if not prereq_satisfied:
                continue

            # Check if course teaches any missing skills
            gained_emb = course.get("gained_emb")
            if gained_emb is None:
                teaches_missing = False
            else:
                if gained_emb.size == 0 or len(missing_skills) == 0:
                    teaches_missing = False
                else:
                    sim_matrix = cosine_similarity(gained_emb, missing_emb)
                    teaches_missing = np.any(sim_matrix >= coverage_threshold)

            if teaches_missing:
                # Add course to trajectory
                covered_missing_skills = [missing_skills[j] for i in range(len(course.get(
                    "skills_gained", []))) for j in range(len(missing_skills)) if sim_matrix[i][j] >= coverage_threshold]
                covered_missing_skills = list(set(covered_missing_skills))
                skills_covered.extend(covered_missing_skills)

                trajectory.append({
                    "title": course["title"],
                    "description": course.get("content", ""),
                    "aim": course.get("aim", ""),
                    "skills_gained": course.get("skills_gained", []),
                    "covered_skills": covered_missing_skills,
                    "credits": course.get("credits"),
                    "duration": extract_numeric(course.get('credits')) * 28,
                    "url": course.get("url", f"https://utwente.osiris-student.nl/onderwijscatalogus/extern/cursus?cursuscode={course.get('course_code')}&collegejaar={academic_year}")
                })
                visited_courses.add(course_id)

                # Update user skills
                for skill in course.get("skills_gained", []):
                    if skill not in user_skills:
                        user_skills.append(skill)

                # Recompute embeddings after skill update
                user_emb = embedding_model.encode(
                    user_skills) if user_skills else None
                target_emb = embedding_model.encode(
                    target_skills_clean) if target_skills_clean else None

                # Recalculate missing skills
                has_skills = len(user_skills) > 0 and len(
                    target_skills_clean) > 0
                if has_skills:
                    sim = cosine_similarity(target_emb, user_emb)
                    missing_skills = [target_skills_clean[i] for i in range(
                        len(target_skills_clean)) if sim[i].max() < coverage_threshold]
                else:
                    missing_skills = target_skills_clean.copy()

                missing_emb = embedding_model.encode(
                    missing_skills) if missing_skills else None

                progress = True
                break  # take one course per iteration

    # Build insight
    target_emb = embedding_model.encode(
        target_skills_clean) if target_skills_clean else None
    has_skills = len(user_skills) > 0 and len(target_skills_clean) > 0
    if has_skills:
        user_emb_final = embedding_model.encode(
            user_skills) if user_skills else None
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
