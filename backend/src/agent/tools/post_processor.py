import re
import unicodedata

# List of common filler phrases to remove
FILLER_PHRASES = [
    r"^knowledge of\s+",
    r"^understanding of\s+",
    r"^basic knowledge of\s+",
    r"^basic knowledge\s+",
    r"^background in\s+",
    r"^experience in\s+",
    r"^familiarity with\s+",
    r"^ability to work with\s+",
    r"^good command of\s+",
    r"^introductory knowledge of\s+",
    r"^prior understanding of\s+",
    r"^basic\s+",
]

# Detect course codes
COURSE_CODE_PATTERN = re.compile(r"\(\d{6,}\)?$")

# Matches "or" splits in skill text
OR_SPLIT_PATTERN = re.compile(r'\b or \b', re.IGNORECASE)

# Checks if a skill is a course code
def is_course_code(skill):
    return bool(COURSE_CODE_PATTERN.search(skill))

# Words that are too generic on their own
FRAGMENT_WORDS = {
    "structure", "context", "background", "basics", 
    "fundamentals", "data", "communication", "discussion", 
    "referencing", "visualization"
}

# Checks if a skill is a fragment word
def is_fragment(skill):
    return skill in FRAGMENT_WORDS

# Remove duplicate groups of skills
def remove_duplicate_groups(groups):
    seen = []
    result = []
    for group in groups:
        key = tuple(sorted(group))
        if key not in seen:
            seen.append(key)
            result.append(group)
    return result

# Normalize a skill
def normalize_skill(skill):
    if not isinstance(skill, str):
        return ""
    
    # Normalize unicode
    skill = unicodedata.normalize("NFKC", skill)
    skill = skill.lower().strip()

    # Preserve course code exactly
    if is_course_code(skill):
        if re.search(r"\(\d{6,}$", skill):
            skill = skill + ")"
        return skill.strip()
    
    # Remove all parentheses content except course codes
    skill = re.sub(r"\([^)]*\)", "", skill).strip()

    # Remove common filler phrases
    for pattern in FILLER_PHRASES:
        skill = re.sub(pattern, "", skill).strip()

    # Remove '(or equivalent)" at the end
    skill = re.sub(r"\s*\(or equivalent[^)]*\)\s*$", "", skill).strip()

    # Strip punctuation
    skill = skill.strip(".,;:(")
    if skill.endswith(")") and "(" not in skill:
        skill = skill[:-1]
    skill = skill.strip(".,;:")

    # Normalize whitespace
    skill = re.sub(r"\s+", " ", skill)

    return skill.strip()

# Normalize prerequisite groups
def normalize_groups(groups):
    result = []
    for group in groups:
        normalized = []
        for skill in group:
            norm = normalize_skill(skill)

            # Remove empty, fragment, or duplicate entries within group
            if norm and not is_fragment(norm) and norm not in normalized:
                normalized.append(norm)
        if normalized:
            result.append(normalized)
    return result

# Normalize skills gained
def normalize_skills_gained(skills, normalizer=None):
    result = []
    for skill in skills:
        # Perserve course codes exactly
        if is_course_code(skill):
            norm = skill
        else:
            norm = normalize_skill(skill)
                
        if norm and not is_fragment(norm) and norm not in result:
            result.append(norm)
    return result

# Checks if a skill contains "or"
def has_real_or(req_text):
    req_text = req_text.lower()

    cleaned = re.sub(r"\(or equivalent[^)]*\)", "", req_text)
    cleaned = re.sub(r"or equivalent", "", cleaned)

    return (" or " in cleaned) or (" and/or " in cleaned)

# splits skills that contains "or"
def split(skill):
    parts = [p.strip() for p in OR_SPLIT_PATTERN.split(skill)]
    last_words = parts[-1].split()

    if len(parts) > 1 and len(last_words) > 1:
        # Append suffic to all parts to keep content
        suffix = " ".join(last_words[1:])
        parts[-1] = last_words[0]
        parts = [f"{p} {suffix}" for p in parts]

    return parts

# Expand groups that contain "or" into multiple groups
def split_or_skills(groups):
    result = []
    for group in groups:
        expanded = [group]

        for skill in group:
            if OR_SPLIT_PATTERN.search(skill):
                parts = split(skill)
                parts = [normalize_skill(p) for p in parts]
                new_expanded = []
                for existing_group in expanded:
                    for part in parts:
                        # Replace original skill with each alternative
                        new_group = [part if s == skill else s for s in existing_group]
                        new_expanded.append(new_group)
                expanded = new_expanded
    
        result.extend(expanded)
    return result

# Add course identity as a skill
def add_course_identity(skills, title, code):
    if isinstance(code, int):
        course_skill = f"{title.lower()} ({code})"
    else:
        course_skill = f"{title.lower()}"
    return [course_skill] + skills

# Post process a course to normalize all skills
def post_process(enriched_course):
    groups = enriched_course.get("prerequisite_skills", [])
    title = enriched_course.get("title", "")
    code = enriched_course.get("course_code", "")

    groups = remove_duplicate_groups(groups)
    groups = normalize_groups(groups)
    groups = split_or_skills(groups)
    
    groups = [g for g in groups if g]
    enriched_course["prerequisite_skills"] = groups

    skills_gained = enriched_course.get("skills_gained", [])
    skills_gained = normalize_skills_gained(skills_gained)
    skills_gained = add_course_identity(skills_gained, title, code)
    enriched_course["skills_gained"] = skills_gained
    return enriched_course