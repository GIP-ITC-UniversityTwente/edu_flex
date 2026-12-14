"""Schemas for LLM output. LLM output is untrusted: parse and validate it here before use."""
import json

from pydantic import BaseModel, ConfigDict, StrictStr, ValidationError, field_validator

MAX_ERROR_CHARS = 500
LEARNER_LEVELS = ("beginner", "intermediate", "advanced")


class _Lenient(BaseModel):
    # Extra keys from the model are ignored, not an error: they are dropped from the result.
    model_config = ConfigDict(extra="ignore")


class _SkillList(_Lenient):
    skills: list[StrictStr]

    @field_validator("skills")
    @classmethod
    def _strip_and_drop_empty(cls, skills):
        # Non-strings are already rejected by StrictStr; here only whitespace is tidied.
        return [s.strip() for s in skills if s.strip()]


class CurrentProfile(_SkillList):
    pass


class FutureProfile(_SkillList):
    target_job: StrictStr = ""


class ProfileOutput(_Lenient):
    """Output of PROFILE_PROMPT. title, description and target_job may be missing
    (the route used .get(..., "") before); both skill lists are required."""
    title: StrictStr = ""
    description: StrictStr = ""
    level: str | None = None
    current_profile: CurrentProfile
    future_profile: FutureProfile

    @field_validator("level", mode="before")
    @classmethod
    def _known_level_or_none(cls, v):
        # The learner's starting level in the target field. Lenient on purpose: an
        # unknown or missing value becomes None (no retry), so it cannot cost skills.
        if isinstance(v, str) and v.strip().lower() in LEARNER_LEVELS:
            return v.strip().lower()
        return None


# Skill suggestions for the course and profile forms (F31). The prompts ask for
# 3-8 skills and 0-5 prerequisites; these caps only stop runaway or injected output.
MAX_SUGGESTED_SKILLS = 20
MAX_SKILL_CHARS = 100


def _tidy_suggestions(items):
    """Strip, drop empty and over-long items, drop case-insensitive repeats, cap the count."""
    seen, kept = set(), []
    for item in items:
        item = item.strip()
        if not item or len(item) > MAX_SKILL_CHARS or item.lower() in seen:
            continue
        seen.add(item.lower())
        kept.append(item)
    return kept[:MAX_SUGGESTED_SKILLS]


class ProfileSkillSuggestion(_Lenient):
    """Output of PROFILE_PROMPT_SKILLS: {"skills": [...]}; other keys are dropped."""
    skills: list[StrictStr]

    @field_validator("skills")
    @classmethod
    def _tidy_skills(cls, skills):
        return _tidy_suggestions(skills)


class CourseSkillSuggestion(ProfileSkillSuggestion):
    """Output of COURSE_PROMPT_PREREQUISITE_SKILLS; prerequisite_skills may be missing."""
    prerequisite_skills: list[StrictStr] = []

    @field_validator("prerequisite_skills")
    @classmethod
    def _tidy_prerequisites(cls, skills):
        return _tidy_suggestions(skills)


def format_validation_error(err: ValidationError) -> str:
    """Short, model-readable summary: one 'path: message' per problem."""
    parts = []
    for e in err.errors():
        loc = ".".join(str(p) for p in e["loc"]) or "(root)"
        parts.append(f"{loc}: {e['msg']}")
    return "; ".join(parts)[:MAX_ERROR_CHARS]


FOLLOW_UP_CATEGORIES = ("change", "new_request", "no_change", "injection")


class FollowUpCheckOutput(_Lenient):
    """Output of FOLLOW_UP_CHECK_PROMPT (D45). `reason` is for traces and the eval only:
    it is model text and is never shown to learners."""
    category: StrictStr
    reason: StrictStr = ""

    @field_validator("category")
    @classmethod
    def _known_category(cls, value):
        value = value.strip().lower()
        if value not in FOLLOW_UP_CATEGORIES:
            raise ValueError(f"category must be one of {', '.join(FOLLOW_UP_CATEGORIES)}")
        return value

    @field_validator("reason")
    @classmethod
    def _short_reason(cls, value):
        return value.strip()[:200]


def parse_follow_up_check(text):
    """Parse and validate a FOLLOW_UP_CHECK_PROMPT reply: (FollowUpCheckOutput, None) or (None, error)."""
    return parse_reply(text, FollowUpCheckOutput)


def parse_profile(text):
    """Parse and validate a PROFILE_PROMPT reply.

    Returns (ProfileOutput, None) on success or (None, error message) on failure.
    """
    return parse_reply(text, ProfileOutput)


def parse_reply(text, schema):
    """Parse a model reply as one JSON object and validate it against `schema`.

    Returns (instance, None) on success or (None, error message) on failure.
    """
    if not text or not text.strip():
        return None, "empty reply"
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        return None, f"not valid JSON ({e.msg} at line {e.lineno} column {e.colno})"
    if not isinstance(data, dict):
        return None, f"expected a JSON object, got {type(data).__name__}"
    try:
        return schema.model_validate(data), None
    except ValidationError as e:
        return None, format_validation_error(e)
