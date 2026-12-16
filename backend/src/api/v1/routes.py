import json
import logging
import re
from flask import Blueprint, Response, request, jsonify, stream_with_context
from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity,
)

from src import db
from src.config import Config
from src.models import Course, Profile, Path
from src.agent.llm_client import OllamaLLMClient, get_llm_client
from src.agent.tools.skill_pipeline import SkillPipeline, ProfileSkillPipeline
from src.agent.tools.path_tools import (
    DatabaseCatalog, Profile as PathProfile, apply_corrections, build_path, catalogue_fit, clarification,
    NO_CHANGE_HINT, conversation_status, conversation_text,
    extract_profile, path_status, search_courses)
from src.agent.tools.profile_pipeline import ProfilePipeline
from src.agent.tools.follow_up_check import BLOCKING as FOLLOW_UP_BLOCKING, FollowUpCheck
from src.store.user import get_user_by_id, is_admin
from src.store import chat as chat_store
from src.store import progress as progress_store
from src.store import feedback as feedback_store
from src.store import metrics as metrics_store
from src.utils.prerequisites import as_prerequisite_groups
from src.api.auth.limiter import limiter
from src.tracing import content_enabled, get_tracer, set_attrs, set_content
from src.agent.course_vectors import refresh_course_embedding
from src.agent.course_levels import set_author_level, course_difficulties
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode

routes_bp = Blueprint('routes_bp', __name__)

# Longest /generate description accepted. The app builds descriptions from two
# occupational profiles; the longest current pair is 21,193 characters (measured
# 2026-12-11), so this refuses no real request (owner choice, Phase 3 step 3).
GENERATE_MAX_CHARS = 24000

# Profile extraction failure (ProfilePipeline.last_failure) -> HTTP status,
# reason code and message for /generate (Phase 3 step 3c)
PROFILE_FAILURES = {
    "timeout": (504, "model_timeout",
                "The language model did not answer in time. Please try again."),
    "unavailable": (503, "model_unavailable",
                    "The language model is unavailable. Please try again later."),
    "invalid": (502, "model_invalid_output",
                "The language model gave no usable answer. Please rephrase and try again."),
}


def _generate_input(data):
    """(description, None) for a valid /generate body, else (None, (error, status)).

    The description must be a non-empty string of at most GENERATE_MAX_CHARS
    characters after trimming surrounding whitespace.
    """
    if not isinstance(data, dict):
        return None, ("Request body must be a JSON object", 400)
    description = data.get('description')
    if description is None:
        return None, ("Missing 'description'", 400)
    if not isinstance(description, str):
        return None, ("'description' must be a string", 400)
    description = description.strip()
    if not description:
        return None, ("Missing 'description'", 400)
    if len(description) > GENERATE_MAX_CHARS:
        return None, (f"'description' is longer than {GENERATE_MAX_CHARS} characters", 413)
    return description, None


FORM_TITLE_MAX_CHARS = 300
FORM_DIFFICULTY_MAX_CHARS = 50


def _form_helper_input(data, what):
    """((title, description, difficulty), None) for a valid skill-helper body, else
    (None, (error, status)) (F31). The title comes from `label`; title and description
    must be non-empty strings, the description at most GENERATE_MAX_CHARS characters
    like /generate (D27); difficulty is optional."""
    if not isinstance(data, dict):
        return None, ("Request body must be a JSON object", 400)
    fields = {}
    for key, name, limit in (("label", "title", FORM_TITLE_MAX_CHARS),
                             ("description", "description", GENERATE_MAX_CHARS),
                             ("difficulty", "difficulty", FORM_DIFFICULTY_MAX_CHARS)):
        value = data.get(key)
        if value is None:
            fields[name] = None
            continue
        if not isinstance(value, str):
            return None, (f"'{key}' must be a string", 400)
        value = value.strip()
        if len(value) > limit:
            return None, (f"'{key}' is longer than {limit} characters", 413)
        fields[name] = value or None
    if not fields["title"] or not fields["description"]:
        return None, (f"Missing 'description' and 'title' of the {what}", 400)
    return (fields["title"], fields["description"], fields["difficulty"]), None


@routes_bp.route('/generate', methods=['POST'])
@limiter.limit("20 per minute")
@jwt_required(optional=True)
def generate_trajectory():
    """A learning path from the learner's description.

    Logged-in learners keep the turn in their chat history (Phase 3 step 4, D30):
    an optional `session_id` continues one of their sessions, otherwise a new
    session starts; the response carries `session_id`. Anonymous requests are
    not stored (`session_id` null) and a `session_id` they send is ignored.
    In a continued session the learner's earlier messages go to the profile
    prompt with the new one, so follow-ups build on them (D42).
    Traced as one `generate` span with a child per step (see src/tracing.py).
    `/generate/stream` does the same work and also reports each stage.
    """
    with get_tracer().start_as_current_span("generate") as span:
        data = request.get_json(silent=True)
        user_id = get_jwt_identity()
        prepared, problem = _generate_prepare(span, data, user_id)
        if problem:
            return jsonify(problem[0]), problem[1]
        body, status = _drain(_generate_steps(span, user_id, *prepared))
        return jsonify(body), status


@routes_bp.route('/generate/stream', methods=['POST'])
@limiter.limit("20 per minute")
@jwt_required(optional=True)
def generate_trajectory_stream():
    """/generate that reports its progress (D40, frontend backlog item 27).

    Same body and checks as /generate. A bad request or an unknown session
    is answered at once, as a normal JSON error. Otherwise the answer is
    NDJSON (one JSON object per line), sent as the work goes: a line
    {"type": "stage", "stage": ...} as each stage starts (reading,
    searching, checking, building), then one line {"type": "result",
    "status": <HTTP status /generate would give>, "body": <its body>}.
    """
    data = request.get_json(silent=True)
    user_id = get_jwt_identity()
    # Started by hand so the span lasts while the answer streams
    span = get_tracer().start_span("generate", attributes={"eduflex.stream": True})
    with trace.use_span(span, end_on_exit=False):
        prepared, problem = _generate_prepare(span, data, user_id)
    if problem:
        span.end()
        return jsonify(problem[0]), problem[1]

    def lines():
        with trace.use_span(span, end_on_exit=True):
            steps = _generate_steps(span, user_id, *prepared)
            while True:
                try:
                    stage = next(steps)
                except StopIteration as done:
                    body, status = done.value
                    break
                yield _ndjson({"type": "stage", "stage": stage})
            yield _ndjson({"type": "result", "status": status, "body": body})

    return Response(stream_with_context(lines()), mimetype="application/x-ndjson",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


def _ndjson(event: dict) -> str:
    return json.dumps(event) + "\n"


def _drain(steps):
    """Run a step generator to its end; return what it returns."""
    while True:
        try:
            next(steps)
        except StopIteration as done:
            return done.value


def _generate_prepare(span, data, user_id):
    """Check the /generate body and the learner's chat session before any work.

    Returns ((description, session), None), or (None, (error body, status)).
    """
    user_description, problem = _generate_input(data)
    if problem:
        error, status = problem
        set_attrs(span, **{"eduflex.outcome": "bad_request", "eduflex.bad_request": error})
        return None, ({"error": error}, status)

    set_attrs(span, **{"eduflex.input_chars": len(user_description)})
    set_content(span, "eduflex.input", user_description)

    # The learner's chat session: checked before the model is called
    session = None
    session_id = data.get("session_id")
    if user_id and session_id is not None:
        session = chat_store.find_session(user_id, session_id)
        if session is None:
            set_attrs(span, **{"eduflex.outcome": "session_not_found"})
            return None, ({"error": "Chat session not found", "reason": "session_not_found"}, 404)
    return (user_description, session), None


def _generate_steps(span, user_id, user_description, session):
    """The /generate work. Yields each stage's name as it starts; returns
    (body, HTTP status)."""
    yield "reading"
    try:
        # Fixed workflow over the path tools (D25, src/agent/tools/path_tools.py)
        pipeline = ProfilePipeline(get_llm_client())
        # /generate/stream runs these steps after its view has returned, when the session
        # object checked in _generate_prepare is detached from the database session;
        # load it again so its messages can be read and the turn added to it
        if session is not None:
            session = chat_store.find_session(user_id, session.id)
        # A continued session: the learner's earlier messages go to the profile prompt (D42)
        earlier = chat_store.earlier_learner_messages(session) if session is not None else []
        set_attrs(span, **{"eduflex.earlier_messages": len(earlier)})
        if earlier:
            # D45: check the follow-up in its own call first. Fails closed: no answer, no profile.
            check = FollowUpCheck(pipeline.llm)
            category = check.run(user_description, earlier)
            set_attrs(span, **{"eduflex.follow_up_check": category or "failed"})
            if category is None:
                status, reason, message = PROFILE_FAILURES.get(check.last_failure, PROFILE_FAILURES["invalid"])
                set_attrs(span, **{"eduflex.outcome": "follow_up_check_failed", "eduflex.failure": reason})
                span.set_status(Status(StatusCode.ERROR, "follow-up check failed"))
                return {"error": message, "reason": reason}, status
            if category in FOLLOW_UP_BLOCKING:
                # No change asked, or an attempt to instruct the system: no new path; the turn is kept
                logging.info("Follow-up not processed: %s", category)
                return _history_reply(span, user_id, session, user_description, "", user_description,
                                      _no_change_reply()), 200
            if category == "new_request":
                earlier = []  # a complete new request: the earlier messages must not leak in
        profile = extract_profile(user_description, pipeline.llm, pipeline=pipeline, earlier=earlier)
        if not profile:
            status, reason, message = PROFILE_FAILURES.get(
                pipeline.last_failure, PROFILE_FAILURES["invalid"])
            set_attrs(span, **{"eduflex.outcome": "profile_failed", "eduflex.failure": reason})
            span.set_status(Status(StatusCode.ERROR, "profile extraction failed"))
            return {"error": message, "reason": reason}, status
        # Course search reads the whole conversation (D45); a follow-up without a goal is no_change
        agent_response = yield from _path_steps(profile, conversation_text(user_description, earlier), user_id)
        status = conversation_status(agent_response["status"], bool(earlier))
        agent_response.update(status=status, clarification=clarification(status))
    except Exception as e:
        logging.exception("Path generation failed: %s", e)
        db.session.rollback()
        set_attrs(span, **{"eduflex.outcome": "error"})
        span.record_exception(e)
        span.set_status(Status(StatusCode.ERROR, type(e).__name__))
        return {"error": "Path generation failed. Please try again.", "reason": "internal_error"}, 500

    # Keep the turn in the learner's history (logged in only)
    return _history_reply(span, user_id, session, user_description, profile.title,
                          user_description, agent_response), 200


def _no_change_reply() -> dict:
    """The /generate reply for a follow-up that asks for no change or was blocked (D45)."""
    return {"title": "", "description": "", "level": None, "current_skills": [], "target_skills": [],
            "trajectory": [], "skills_covered": [], "skills_missing": [],
            "status": "no_change", "clarification": NO_CHANGE_HINT}


def _path_reply(profile, learner_text: str, user_id, corrections: dict | None = None) -> dict:
    """The /generate reply for a profile: course search, catalogue fit, path, status.

    With corrections (D37, /generate/refine) the learner's corrections are
    applied to the current skills and the courses before the path is built.
    """
    return _drain(_path_steps(profile, learner_text, user_id, corrections))


def _path_steps(profile, learner_text: str, user_id, corrections: dict | None = None):
    """_path_reply as steps: yields each stage's name as it starts (D40)."""
    yield "searching"
    # Public courses, plus the learner's own private ones (F22)
    catalog = DatabaseCatalog(user_id=user_id)
    courses = search_courses(profile.target_skills, profile.level, catalog, learner_text=learner_text)
    # Empty path when the request lies outside the catalogue (F24); judged on
    # every course, so leaving courses out does not change it
    yield "checking"
    fit = catalogue_fit(profile.target_skills, courses, catalog, learner_text)
    current = profile.current_skills
    if corrections:
        current, courses = apply_corrections(current, courses, **corrections)
    yield "building"
    path = build_path(current, profile.target_skills, courses, fit=fit)
    status = path_status(profile, path)
    return {
        "title": profile.title,
        "description": profile.description,
        "level": profile.level,
        "current_skills": current,
        "target_skills": profile.target_skills,
        "trajectory": path.trajectory,
        "skills_covered": path.skills_covered,
        "skills_missing": path.skills_missing,
        "status": status,
        "clarification": clarification(status),
    }


def _trace_id(span):
    """The span's trace id as 32 hex characters; None when tracing is off."""
    ctx = span.get_span_context()
    return format(ctx.trace_id, "032x") if ctx.is_valid else None


def _reply_with_history(span, user_id, session, turn_text: str, profile_title: str,
                        learner_text: str, agent_response: dict):
    """_history_reply as a 200 JSON answer."""
    return jsonify(_history_reply(span, user_id, session, turn_text, profile_title,
                                  learner_text, agent_response)), 200


def _history_reply(span, user_id, session, turn_text: str, profile_title: str,
                   learner_text: str, agent_response: dict) -> dict:
    """Store the turn for a logged-in learner; return the path with the session id.

    turn_text is what the history shows as the learner's message; the session
    title comes from the profile title, else the learner's text.
    """
    # Feedback on this path refers to it by its trace (D39); kept in history too
    agent_response["trace_id"] = _trace_id(span)
    saved_id, history = None, "anonymous"
    if user_id:
        with get_tracer().start_as_current_span("db.save_history"):
            try:
                title = chat_store.session_title(profile_title, learner_text)
                saved_id = chat_store.save_turn(user_id, session, turn_text, agent_response, title)
                history = "continued" if session is not None else "new"
            except Exception as e:
                # The path is still returned; only the history entry is lost
                logging.exception("Saving chat history failed: %s", e)
                db.session.rollback()
                history = "failed"
    agent_response["session_id"] = saved_id

    set_attrs(span, **{
        "eduflex.history": history,
        "eduflex.outcome": "ok",
        "eduflex.path_length": len(agent_response["trajectory"]),
        "eduflex.path_status": agent_response["status"],
    })
    set_content(span, "eduflex.output", json.dumps(agent_response))
    return agent_response


# Bounds for /generate/refine lists: far above a real path (at most a few
# dozen skills and courses), low enough to keep the request small
REFINE_MAX_ITEMS = 100
REFINE_MAX_ITEM_CHARS = 300
REFINE_SUMMARY_MAX_CHARS = 2000
REFINE_LISTS = ("current_skills", "target_skills", "known_skills", "excluded_courses", "completed_courses")
LEVELS = ("beginner", "intermediate", "advanced")


def _refine_input(data):
    """(fields, None) for a valid /generate/refine body, else (None, (error, status))."""
    description, problem = _generate_input(data)
    if problem:
        return None, problem
    fields = {"description": description}
    for name in REFINE_LISTS:
        value = data.get(name, [])
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            return None, (f"'{name}' must be a list of strings", 400)
        items = [v.strip() for v in value if v.strip()]
        if len(items) > REFINE_MAX_ITEMS or any(len(v) > REFINE_MAX_ITEM_CHARS for v in items):
            return None, (f"'{name}' allows at most {REFINE_MAX_ITEMS} items of at most "
                          f"{REFINE_MAX_ITEM_CHARS} characters", 400)
        fields[name] = list(dict.fromkeys(items))
    if not fields["target_skills"]:
        return None, ("Missing 'target_skills'", 400)
    title = data.get("title") or ""
    if not isinstance(title, str) or len(title) > FORM_TITLE_MAX_CHARS:
        return None, (f"'title' must be a string of at most {FORM_TITLE_MAX_CHARS} characters", 400)
    fields["title"] = title.strip()
    summary = data.get("summary") or ""
    if not isinstance(summary, str) or len(summary) > REFINE_SUMMARY_MAX_CHARS:
        return None, (f"'summary' must be a string of at most {REFINE_SUMMARY_MAX_CHARS} characters", 400)
    fields["summary"] = summary.strip()
    level = data.get("level")
    if level is not None and level not in LEVELS:
        return None, (f"'level' must be one of {', '.join(LEVELS)} or null", 400)
    fields["level"] = level
    return fields, None


def _corrections_text(fields: dict) -> str:
    """The learner's message for a refine turn in the chat history."""
    parts = [f"{label}: {', '.join(fields[name])}." for name, label in (
        ("known_skills", "I already know"), ("completed_courses", "I have done"),
        ("excluded_courses", "Leave out"),
    ) if fields[name]]
    return " ".join(["Correct the path."] + parts)


@routes_bp.route('/generate/refine', methods=['POST'])
@limiter.limit("20 per minute")
@jwt_required(optional=True)
def refine_trajectory():
    """A corrected path without asking the model again (D37).

    The body carries what a /generate reply gave (`title`, `level`,
    `current_skills`, `target_skills`, and its `description` as `summary`),
    the learner's text (`description`) and
    the corrections: `known_skills` count as had, `completed_courses` are left
    out and their skills count as had, `excluded_courses` are left out. The
    reply has the /generate shape plus `learner_text`, so a turn from the
    history can be refined again. `session_id` works as for /generate.
    """
    with get_tracer().start_as_current_span("generate.refine") as span:
        data = request.get_json(silent=True)
        fields, problem = _refine_input(data)
        if problem:
            error, status = problem
            set_attrs(span, **{"eduflex.outcome": "bad_request", "eduflex.bad_request": error})
            return jsonify({"error": error}), status
        set_attrs(span, **{f"eduflex.{name}": len(fields[name])
                           for name in ("known_skills", "excluded_courses", "completed_courses")})

        user_id = get_jwt_identity()
        session = None
        session_id = data.get("session_id")
        if user_id and session_id is not None:
            session = chat_store.find_session(user_id, session_id)
            if session is None:
                set_attrs(span, **{"eduflex.outcome": "session_not_found"})
                return jsonify({"error": "Chat session not found", "reason": "session_not_found"}), 404

        try:
            profile = PathProfile(title=fields["title"], description=fields["summary"], level=fields["level"],
                                  current_skills=fields["current_skills"],
                                  target_skills=fields["target_skills"])
            corrections = {name: fields[name]
                           for name in ("known_skills", "excluded_courses", "completed_courses")}
            agent_response = _path_reply(profile, fields["description"], user_id, corrections)
            agent_response["learner_text"] = fields["description"]
        except Exception as e:
            logging.exception("Path refinement failed: %s", e)
            db.session.rollback()
            set_attrs(span, **{"eduflex.outcome": "error"})
            span.record_exception(e)
            span.set_status(Status(StatusCode.ERROR, type(e).__name__))
            return jsonify({"error": "Rebuilding the path failed. Please try again.",
                            "reason": "internal_error"}), 500

        return _reply_with_history(span, user_id, session, _corrections_text(fields), fields["title"],
                                   fields["description"], agent_response)


@routes_bp.route('/generate/skills', methods=['POST'])
@limiter.limit("20 per minute")
def generate_skills():
    """Generate list of skills for a given course descrption"""
    fields, problem = _form_helper_input(request.get_json(silent=True), "course")
    if problem:
        return jsonify({"error": problem[0]}), problem[1]
    title, description, difficulty = fields

    # Not stored: a form helper, not a conversation (D30)
    try:
        llm = get_llm_client()
        pipeline = SkillPipeline(llm)

        agent_response = pipeline.run(
            title=title, description=description, difficulty=difficulty)

        if not agent_response:
            return jsonify({"error": "Failed to generate the skills"}), 500

    except Exception as e:
        return _internal_error("Skill generation failed", e)

    return jsonify(agent_response), 200


@routes_bp.route('/profile/generate/skills', methods=['POST'])
@limiter.limit("20 per minute")
def profile_generate_skills():
    """Generate list of skills for a given profile descrption"""
    fields, problem = _form_helper_input(request.get_json(silent=True), "profile")
    if problem:
        return jsonify({"error": problem[0]}), problem[1]
    title, description, _ = fields

    # Not stored: a form helper, not a conversation (D30)
    try:
        llm = get_llm_client()
        pipeline = ProfileSkillPipeline(llm)

        agent_response = pipeline.run(
            title=title, description=description)

        if not agent_response:
            return jsonify({"error": "Failed to generate the skills"}), 500

    except Exception as e:
        return _internal_error("Skill generation failed", e)

    return jsonify(agent_response), 200


@routes_bp.route('/chat/sessions', methods=['GET'])
@jwt_required()
def list_chat_sessions():
    """The logged-in learner's chat sessions, most recently used first (D30)."""
    return jsonify({"sessions": chat_store.list_sessions(get_jwt_identity())}), 200


@routes_bp.route('/chat/sessions/<session_id>', methods=['GET'])
@jwt_required()
def get_chat_session(session_id: str):
    """One of the learner's sessions with its messages; 404 for any other id."""
    session = chat_store.get_session(get_jwt_identity(), session_id)
    if session is None:
        return jsonify({"error": "Chat session not found"}), 404
    return jsonify(session), 200


@routes_bp.route('/chat/sessions/<session_id>', methods=['DELETE'])
@jwt_required()
def delete_chat_session(session_id: str):
    """Delete one of the learner's sessions and its messages; 404 for any other id."""
    if not chat_store.delete_session(get_jwt_identity(), session_id):
        return jsonify({"error": "Chat session not found"}), 404
    return jsonify({"status": "deleted", "id": session_id}), 200


@routes_bp.route('/admin/metrics', methods=['GET'])
@jwt_required()
def admin_metrics():
    """Monitoring summary for admins (D47): requests, failures, latency, tokens
    and feedback over the last `days` days (default 7, at most 90)."""
    if not is_admin(get_jwt_identity()):
        return jsonify({"error": "Only admins can see the monitoring summary."}), 403
    days = request.args.get("days", "7")
    if not days.isdigit() or not 1 <= int(days) <= metrics_store.MAX_DAYS:
        return jsonify({"error": f"'days' must be a whole number from 1 to {metrics_store.MAX_DAYS}"}), 400
    return jsonify(metrics_store.summary(int(days))), 200


@routes_bp.route('/profiles', methods=['GET'])
@jwt_required(optional=True)
def get_profiles():
    """Retrieves all occupational profiles."""
    current_user_id = get_jwt_identity()

    if current_user_id:
        profiles = Profile.query.filter(
            (Profile.is_public.is_(True)) |
            (Profile.user_id == current_user_id)
        ).order_by(Profile.id.desc()).all()
    else:
        profiles = Profile.query.filter_by(is_public=True).order_by(
            Profile.id.desc()).all()
    return jsonify([c.to_dict() for c in profiles]), 200


@routes_bp.route('/profiles/<int:profile_id>', methods=['GET'])
@jwt_required(optional=True)
def get_profile(profile_id: int):
    """Retrieves a profile."""
    profile = Profile.query.get_or_404(profile_id)

    current_user_id = get_jwt_identity()

    if not profile.is_public:
        if not current_user_id or getattr(
                profile, 'user_id', None) != current_user_id:
            return jsonify({
                "msg": "This profile is private and you do not have permission to view it."
            }), 403

    return jsonify(profile.to_dict()), 200


@routes_bp.route('/profiles/import', methods=['POST'])
@jwt_required()
@limiter.limit("2 per minute")
def import_profile():
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)

    if user is None:
        return jsonify({"error": "User not authenticated"}), 400

    if 'file' not in request.files:
        return jsonify({"msg": "No file in the request"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"msg": "No file selected"}), 400

    try:
        file_contents = file.read().decode('utf-8')
        data = json.loads(file_contents)
    except ValueError as e:
        # UnicodeDecodeError and JSONDecodeError: about the learner's own file
        # (position of the problem), so the text is safe and useful to show (F29)
        return jsonify({"msg": f"Invalid JSON format: {e}"}), 400

    profiles_list = data if isinstance(data, list) else [data]

    warnings = []
    saved_count = 0

    for index, item in enumerate(profiles_list):
        if not item.get('title'):
            warnings.append(
                f"Profile at index {index} skipped: Missing required 'title'.")
            continue

        try:
            new_profile = Profile(
                title=item.get('title'),
                description=item.get('description'),
                category=item.get('category'),
                is_public=item.get('is_public', False),
                skills=item.get('skills', []),
                user_id=current_user_id
            )
            db.session.add(new_profile)
            saved_count += 1
        except Exception as e:
            logging.warning("Profile import: profile at index %d failed: %s", index, e)
            warnings.append(
                f"Profile at index {index} failed to save: check its fields.")

    if saved_count > 0:
        db.session.commit()

    return jsonify({
        "msg": "Processing complete",
        "processed_count": saved_count,
        "warnings": warnings
    }), 200


@routes_bp.route('/profiles', methods=['POST'])
@jwt_required()
@limiter.limit("2 per minute")
def create_profile():
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)

    if user is None:
        return jsonify({"error": "User not authenticated"}), 400

    data = request.get_json() or {}
    title = data.get('title')
    description = data.get('description')
    is_public = data.get('is_public', False)
    if not title and not description:
        return jsonify({"error": "Missing 'title' and 'description'"}), 400

    skills = data.get('skills', [])

    profile = Profile(
        title=title,
        description=description,
        skills=skills,
        user_id=user["id"],
        is_public=is_public
    )
    db.session.add(profile)
    db.session.commit()

    return jsonify(profile.to_dict()), 201


@routes_bp.route('/profiles/<int:profile_id>', methods=['PUT', 'PATCH'])
@jwt_required()
@limiter.limit("10 per minute")
def edit_profile(profile_id: int):
    user = get_user_by_id(get_jwt_identity())

    if user is None:
        return jsonify({"error": "User not authenticated"}), 400

    profile = Profile.query.get_or_404(profile_id)
    if not _may_change(profile, user["id"]):
        return _forbidden("profile")
    data = request.get_json() or {}

    if 'title' in data:
        profile.title = data['title']
    if 'description' in data:
        profile.content = data['description']

    if 'is_public' in data:
        profile.is_public = bool(data['is_public'])
    if 'skills' in data:
        profile.skills_gained = data['skills']
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Profile update failed", e)

    return jsonify({
        "status": "success",
        "message": "Profile updated successfully",
        "data": profile.to_dict()
    }), 200


@routes_bp.route('/profiles/<int:profile_id>', methods=['DELETE'])
@jwt_required()
def delete_profile(profile_id):
    """
    Deletes a profile by its ID.
    """
    user = get_user_by_id(get_jwt_identity())

    if user is None:
        return jsonify({"error": "Unauthorized to delete this profile"}), 400

    profile = Profile.query.get_or_404(profile_id)
    if not _may_change(profile, user["id"]):
        return _forbidden("profile")

    db.session.delete(profile)

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Profile deletion failed", e)

    return jsonify({
        "status": "success",
        "message": f"Profile with title {profile.title} has been permanently deleted."
    }), 200


@routes_bp.route('/courses', methods=['GET'])
@jwt_required(optional=True)
def get_courses():
    """Retrieves all courses."""
    current_user_id = get_jwt_identity()

    if current_user_id:
        courses = Course.query.filter(
            (Course.is_public.is_(True)) |
            (Course.user_id == current_user_id)
        ).order_by(Course.id.desc()).all()
    else:
        courses = Course.query.filter_by(is_public=True).order_by(
            Course.id.desc()).all()
    return jsonify(_with_difficulty(courses)), 200


@routes_bp.route('/courses/<int:course_id>', methods=['GET'])
@jwt_required(optional=True)
def get_course(course_id: int):
    """Retrieves course by id."""
    course = Course.query.get_or_404(course_id)

    current_user_id = get_jwt_identity()

    if not course.is_public:
        if not current_user_id or getattr(
                course, 'user_id', None) != current_user_id:
            return jsonify({
                "msg": "This course is private and you do not have permission to view it."
            }), 403

    return jsonify(_with_difficulty([course])[0]), 200


@routes_bp.route('/courses', methods=['POST'])
@jwt_required()
@limiter.limit("2 per minute")
def create_course():
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)

    if user is None:
        return jsonify({"error": "User not authenticated"}), 400

    data = request.get_json() or {}
    title = data.get('title')
    content = data.get('content')
    is_public = data.get('is_public', False)
    if not title and not content:
        return jsonify({"error": "Missing 'title' and 'content'"}), 400

    credits = data.get('credits')
    skills_gained = data.get('skills_gained')
    prerequisite_skills = as_prerequisite_groups(data.get('prerequisite_skills'))
    url = data.get('url')

    course = Course(
        title=title, credits=credits,
        content=content,
        skills_gained=skills_gained,
        prerequisite_skills=prerequisite_skills,
        url=url,
        # the edit route already saved it; without it here the course form could not
        # edit a course it had just added (organization is required there, F35)
        organization=data.get('organization'),
        user_id=user["id"],
        is_public=is_public
    )
    db.session.add(course)
    db.session.commit()
    _refresh_embedding(course)
    _set_level(course, data.get('difficulty'))

    return jsonify(_with_difficulty([course])[0]), 201


def _internal_error(what, e):
    """A failure the client cannot fix (F29): log the exception for operators and
    tell the client only what failed, never the exception text (it can carry SQL,
    table names or values)."""
    logging.exception("%s: %s", what, e)
    return jsonify({"error": f"{what}. Please try again.", "reason": "internal_error"}), 500


def _forbidden(what):
    return jsonify({"error": f"You do not have permission to change this {what}."}), 403


def _may_change(item, user_id):
    """Owners change their own courses, profiles and paths; admins change anything (F25)."""
    return getattr(item, "user_id", None) == user_id or is_admin(user_id)


def _refresh_embedding(course):
    """Keep course_embedding in step with a created or edited course (D17).

    A failure here must not undo the course change: the row stays stale and
    `python -m scripts.embed_courses --apply` repairs it.
    """
    try:
        if refresh_course_embedding(course):
            db.session.commit()
    except Exception as e:
        db.session.rollback()
        logging.error("Course embedding refresh failed for course %s: %s", course.id, e)


def _set_level(course, difficulty):
    """Store the author's level from the course form in course_level.

    "unknown" or a missing value keeps any stored level. A failure here must not
    undo the course change; it is logged and the course keeps its old level.
    """
    try:
        if set_author_level(course, difficulty):
            db.session.commit()
    except Exception as e:
        db.session.rollback()
        logging.error("Course level update failed for course %s: %s", course.id, e)


def _with_difficulty(courses):
    """Course dicts for the API with `difficulty`: the stored level or "unknown".

    Added here rather than in Course.to_dict, so the course dicts the path
    pipeline uses stay as they are.
    """
    dicts = [c.to_dict() for c in courses]
    try:
        levels = course_difficulties(c.id for c in courses)
    except Exception as e:
        db.session.rollback()
        logging.error("Course level lookup failed: %s", e)
        levels = {}
    for d in dicts:
        d["difficulty"] = levels.get(d["id"], "unknown")
    return dicts


@routes_bp.route('/courses/<int:course_id>', methods=['PUT', 'PATCH'])
@jwt_required()
@limiter.limit("10 per minute")
def edit_course(course_id: int):
    user = get_user_by_id(get_jwt_identity())

    if user is None:
        return jsonify({"error": "User not authenticated"}), 400

    course = Course.query.get_or_404(course_id)
    if not _may_change(course, user["id"]):
        return _forbidden("course")
    data = request.get_json() or {}

    if 'title' in data:
        course.title = data['title']
    if 'credits' in data:
        course.credits = data['credits']
    if 'content' in data:
        course.content = data['content']
    if 'url' in data:
        course.url = data['url']
    if 'is_public' in data:
        course.is_public = bool(data['is_public'])
    if 'skills_gained' in data:
        course.skills_gained = data['skills_gained']
    if 'prerequisite_skills' in data:
        course.prerequisite_skills = as_prerequisite_groups(data['prerequisite_skills'])
    if 'organization' in data:
        course.organization = data['organization']

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Course update failed", e)
    _refresh_embedding(course)
    _set_level(course, data.get('difficulty'))

    # 5. Return the updated resource context
    return jsonify({
        "status": "success",
        "message": "Course updated successfully",
        "data": _with_difficulty([course])[0]
    }), 200


@routes_bp.route('/courses/<int:course_id>', methods=['DELETE'])
@jwt_required()
def delete_course(course_id):
    """
    Deletes a course by its ID.
    """
    user = get_user_by_id(get_jwt_identity())

    if user is None:
        return jsonify({"error": "Unauthorized to delete this course"}), 400

    course = Course.query.get_or_404(course_id)
    if not _may_change(course, user["id"]):
        return _forbidden("course")

    db.session.delete(course)

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Course deletion failed", e)

    return jsonify({
        "status": "success",
        "message": f"Course with ID {course_id} has been permanently deleted."
    }), 200


@routes_bp.route('/models', methods=['GET'])
def list_models():
    llm = OllamaLLMClient(host=Config.LLM_HOST, port=Config.LLM_PORT)
    models = llm.list_models()
    if models is not None:
        return jsonify(models)
    else:
        return jsonify({"error": "Error executing your request. Please try again..."})


@routes_bp.route('/paths', methods=['GET'])
@jwt_required(optional=True)
def get_paths():
    """Retrieves all learning paths."""
    current_user_id = get_jwt_identity()

    if current_user_id:
        paths = Path.query.filter(
            (Path.is_public.is_(True)) |
            (Path.user_id == current_user_id)
        ).order_by(Path.id.desc()).all()
    else:
        paths = Path.query.filter_by(is_public=True).order_by(
            Path.id.desc()).all()
    return jsonify([c.to_dict() for c in paths]), 200


@routes_bp.route('/paths/<int:path_id>', methods=['GET'])
@jwt_required(optional=True)
def get_path(path_id: int):
    """Retrieves path by id."""
    path = Path.query.get_or_404(path_id)

    current_user_id = get_jwt_identity()

    if not path.is_public:
        if not current_user_id or getattr(
                path, 'user_id', None) != current_user_id:
            return jsonify({
                "msg": "This path is private and you do not have permission to view it."
            }), 403

    data = path.to_dict()
    if current_user_id and getattr(path, 'user_id', None) == current_user_id:
        data["completed_courses"] = _owner_progress(path_id)
    return jsonify(data), 200


def _owner_progress(path_id):
    """The owner's ticked courses (D38). Progress is extra: if it cannot be
    read (for example before the path_progress migration), the path still
    loads, without it."""
    try:
        return progress_store.completed_courses(path_id)
    except Exception as e:
        db.session.rollback()
        logging.warning("Reading progress of path %s failed: %s", path_id, e)
        return []


PROGRESS_MAX_ITEMS = 100


def _path_course_titles(path):
    """Course titles on a saved path, in order (the library's `label`)."""
    learning_path = path.learning_path if isinstance(path.learning_path, dict) else {}
    courses = learning_path.get("courses")
    return [c["label"] for c in courses if isinstance(c, dict) and isinstance(c.get("label"), str)] \
        if isinstance(courses, list) else []


FEEDBACK_REASON_MAX_CHARS = 1000
FEEDBACK_MAX_TITLES = 50
FEEDBACK_TITLE_MAX_CHARS = 300
HEX32 = re.compile(r"^[0-9a-f]{32}$")


class _FeedbackError(ValueError):
    pass


def _feedback_rating(data):
    """rating (1 or -1, required) and reason (optional, trimmed, capped)."""
    rating = data.get("rating")
    if isinstance(rating, bool) or rating not in (1, -1):
        raise _FeedbackError("'rating' must be 1 (useful) or -1 (not useful).")
    reason = data.get("reason")
    if reason is not None and not isinstance(reason, str):
        raise _FeedbackError("'reason' must be text.")
    reason = (reason or "").strip() or None
    if reason and len(reason) > FEEDBACK_REASON_MAX_CHARS:
        raise _FeedbackError(f"'reason' must be at most {FEEDBACK_REASON_MAX_CHARS} characters.")
    return rating, reason


def _feedback_input(data):
    """Fields for new feedback (D39). What the browser says it rated is a
    snapshot only; the learner's text is kept only when TRACE_CONTENT is on."""
    if not isinstance(data, dict):
        raise _FeedbackError("The body must be a JSON object.")
    rating, reason = _feedback_rating(data)
    trace_id = data.get("trace_id")
    if trace_id is not None and not (isinstance(trace_id, str) and HEX32.match(trace_id)):
        raise _FeedbackError("'trace_id' must be 32 lowercase hex characters.")
    titles = data.get("course_titles", [])
    if (not isinstance(titles, list) or len(titles) > FEEDBACK_MAX_TITLES
            or not all(isinstance(x, str) and len(x) <= FEEDBACK_TITLE_MAX_CHARS for x in titles)):
        raise _FeedbackError("'course_titles' must be a list of course titles.")
    target = data.get("target_title")
    if target is not None and not (isinstance(target, str) and len(target) <= FEEDBACK_TITLE_MAX_CHARS):
        raise _FeedbackError("'target_title' must be text of at most 300 characters.")
    learner_text = data.get("learner_text")
    if learner_text is not None and not (isinstance(learner_text, str) and len(learner_text) <= GENERATE_MAX_CHARS):
        raise _FeedbackError("'learner_text' must be text within the description limit.")
    return {
        "rating": rating, "reason": reason, "trace_id": trace_id,
        "course_titles": [x.strip() for x in titles if x.strip()],
        "target_title": (target or "").strip() or None,
        "learner_text": learner_text if content_enabled() else None,
    }


def _record_feedback_span(trace_id, rating, reason):
    """A span per feedback, so trace backends can find it by the rated trace."""
    with get_tracer().start_as_current_span("feedback") as span:
        set_attrs(span, **{"eduflex.feedback.trace_id": trace_id, "eduflex.feedback.rating": rating,
                           "eduflex.feedback.has_reason": reason is not None})
        set_content(span, "eduflex.feedback.reason", reason)


@routes_bp.route('/feedback', methods=['POST'])
@jwt_required(optional=True)
@limiter.limit("10 per minute;100 per day")
def create_feedback():
    """Thumbs up or down on a generated path, by anyone (D39).

    Body: rating (1 or -1), optional reason, trace_id (from the /generate
    reply), course_titles, target_title, learner_text. Answers 201 with the
    feedback id; whoever holds it may change the feedback with PUT.
    """
    try:
        fields = _feedback_input(request.get_json(silent=True))
    except _FeedbackError as e:
        return jsonify({"error": str(e)}), 400
    try:
        feedback_id = feedback_store.create_feedback(user_id=get_jwt_identity(), **fields)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Saving feedback failed", e)
    _record_feedback_span(fields["trace_id"], fields["rating"], fields["reason"])
    return jsonify({"id": feedback_id}), 201


@routes_bp.route('/feedback/<feedback_id>', methods=['PUT'])
@limiter.limit("30 per minute")
def update_feedback(feedback_id: str):
    """Change a feedback's rating and reason (D39). The random id is the key."""
    if not HEX32.match(feedback_id):
        return jsonify({"error": "Feedback not found."}), 404
    data = request.get_json(silent=True)
    try:
        if not isinstance(data, dict):
            raise _FeedbackError("The body must be a JSON object.")
        rating, reason = _feedback_rating(data)
    except _FeedbackError as e:
        return jsonify({"error": str(e)}), 400
    try:
        row = feedback_store.update_feedback(feedback_id, rating, reason)
        if row is not None:
            db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Saving feedback failed", e)
    if row is None:
        return jsonify({"error": "Feedback not found."}), 404
    _record_feedback_span(row.trace_id, rating, reason)
    return jsonify({"id": feedback_id}), 200


@routes_bp.route('/paths/<int:path_id>/progress', methods=['PUT'])
@jwt_required()
@limiter.limit("60 per minute")
def set_path_progress(path_id: int):
    """The path's owner sets the courses they have finished (D38).

    Body: {"completed_courses": [course titles on this path]}. Only the owner
    (not an admin): progress is the learner's own. The stored list follows
    the path's order; titles not on the path are refused.
    """
    path = Path.query.get_or_404(path_id)
    if getattr(path, 'user_id', None) != get_jwt_identity():
        return _forbidden("path")
    data = request.get_json(silent=True)
    items = data.get("completed_courses") if isinstance(data, dict) else None
    if (not isinstance(items, list) or len(items) > PROGRESS_MAX_ITEMS
            or not all(isinstance(i, str) for i in items)):
        return jsonify({"error": "'completed_courses' must be a list of course titles on this path."}), 400
    titles = _path_course_titles(path)
    wanted = {i.strip() for i in items if i.strip()}
    if wanted - set(titles):
        return jsonify({"error": "Some titles are not courses on this path."}), 400
    completed = [t for t in dict.fromkeys(titles) if t in wanted]
    try:
        progress_store.set_completed_courses(path_id, completed)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Saving progress failed", e)
    return jsonify({"completed_courses": completed}), 200


@routes_bp.route('/paths', methods=['POST'])
@jwt_required()
@limiter.limit("2 per minute")
def create_path():
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)

    if user is None:
        return jsonify({"error": "User not authenticated"}), 400

    data = request.get_json() or {}
    difficulty = data.get('difficulty')
    duration_hours = data.get('durationHours')
    is_public = data.get('is_public', False)
    learning_path = data.get('learningPath')
    source_title = data.get('sourceTitle')
    target_title = data.get('targetTitle')
    if not learning_path and not target_title:
        return jsonify(
            {
                "error": "Missing 'learningPath', 'sourceTitle' and 'targetTitle'"
            }
        ), 400

    hours_per_week = data.get('hoursPerWeek')
    milestone_count = data.get('milestoneCount')
    sparkline = data.get('sparkline')
    skills_covered = data.get('skills_covered')
    current_skills = data.get('current_skills')
    target_skills = data.get('target_skills')

    path = Path(
        difficulty=difficulty,
        duration_hours=duration_hours,
        hours_per_week=hours_per_week,
        source_title=source_title,
        target_title=target_title,
        milestone_count=milestone_count,
        learning_path=learning_path,
        sparkline=sparkline,
        user_id=user["id"],
        is_public=is_public,
        skills_covered=skills_covered,
        current_skills=current_skills,
        target_skills=target_skills
    )
    db.session.add(path)
    db.session.commit()

    return jsonify(path.to_dict()), 201


@routes_bp.route('/paths/<int:path_id>', methods=['PATCH'])
@jwt_required()
@limiter.limit("10 per minute")
def publish_path(path_id: int):
    user = get_user_by_id(get_jwt_identity())

    if user is None:
        return jsonify({"error": "User not authenticated"}), 400

    path = Path.query.get_or_404(path_id)
    if not _may_change(path, user["id"]):
        return _forbidden("path")
    data = request.get_json() or {}
    if 'is_public' in data:
        path.is_public = bool(data['is_public'])
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Publishing path failed", e)

    return jsonify({
        "status": "success",
        "message": "Path visibility changed successfully",
        "data": path.to_dict()
    }), 200


@routes_bp.route('/paths/<int:path_id>', methods=['DELETE'])
@jwt_required()
def delete_path(path_id):
    """
    Deletes a path by its ID.
    """
    user = get_user_by_id(get_jwt_identity())

    if user is None:
        return jsonify({"error": "Unauthorized to delete this path"}), 400

    path = Path.query.get_or_404(path_id)
    if not _may_change(path, user["id"]):
        return _forbidden("path")

    db.session.delete(path)

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _internal_error("Path deletion failed", e)

    return jsonify({
        "status": "success",
        "message": f"Path with ID {path_id} has been permanently deleted."
    }), 200
