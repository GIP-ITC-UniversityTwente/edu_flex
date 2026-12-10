"""Schemas for LLM output. LLM output is untrusted: parse and validate it here before use."""
import json

from pydantic import BaseModel, ConfigDict, StrictStr, ValidationError, field_validator

MAX_ERROR_CHARS = 500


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
    current_profile: CurrentProfile
    future_profile: FutureProfile


def format_validation_error(err: ValidationError) -> str:
    """Short, model-readable summary: one 'path: message' per problem."""
    parts = []
    for e in err.errors():
        loc = ".".join(str(p) for p in e["loc"]) or "(root)"
        parts.append(f"{loc}: {e['msg']}")
    return "; ".join(parts)[:MAX_ERROR_CHARS]


def parse_profile(text):
    """Parse and validate a PROFILE_PROMPT reply.

    Returns (ProfileOutput, None) on success or (None, error message) on failure.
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
        return ProfileOutput.model_validate(data), None
    except ValidationError as e:
        return None, format_validation_error(e)
