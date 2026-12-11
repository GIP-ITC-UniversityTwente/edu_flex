import json
import logging
import traceback
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity,
)

from src import db
from src.config import Config
from src.models import Course, ChatMessage, Profile, Path
from src.agent.llm_client import OllamaLLMClient, get_llm_client
from src.agent.tools.profile_pipeline import ProfilePipeline
from src.agent.tools.skill_pipeline import SkillPipeline, ProfileSkillPipeline
from src.agent.tools.trajectory_builder import build_trajectory
from src.agent.tools.skill_normalizer import SkillNormalizer
from src.store.user import get_user_by_id
from src.utils.prerequisites import as_prerequisite_groups
from src.api.auth.limiter import limiter
from src.tracing import get_tracer, set_attrs, set_content
from src.agent.course_vectors import ordered_courses_sql, refresh_course_embedding
from src.agent.course_levels import (
    RANK, level_filter, stored_course_ranks, set_author_level, course_difficulties)
from opentelemetry.trace import Status, StatusCode

routes_bp = Blueprint('routes_bp', __name__)


@routes_bp.route('/generate', methods=['POST'])
@limiter.limit("20 per minute")
def generate_trajectory():
    """Sends a user query to an agent under an existing tracking session ID.

    Traced as one `generate` span with a child per step (see src/tracing.py).
    """
    tracer = get_tracer()
    with tracer.start_as_current_span("generate") as span:
        data = request.get_json() or {}
        user_description = data.get('description')

        if not user_description:
            set_attrs(span, **{"eduflex.outcome": "bad_request"})
            return jsonify({"error": "Missing 'message'"}), 400

        set_attrs(span, **{"eduflex.input_chars": len(user_description)})
        set_content(span, "eduflex.input", user_description)

        # 1. Store User Message in Db
        with tracer.start_as_current_span("db.save_message"):
            user_chat = ChatMessage(
                role='user', content=user_description
            )
            db.session.add(user_chat)
            db.session.commit()

        # 2. Run Agent Executor
        try:
            llm = get_llm_client()
            pipeline = ProfilePipeline(llm)
            normalizer = SkillNormalizer()

            profile = pipeline.run(user_description)
            if profile:
                title = profile.get("title", "")
                description = profile.get("description", "")
                with tracer.start_as_current_span("skills.normalize") as step:
                    current = normalizer.normalize_list(
                        profile["current_profile"]["skills"])
                    future = normalizer.normalize_list(
                        profile["future_profile"]["skills"])
                    set_attrs(step, **{
                        "eduflex.current_skills": len(current),
                        "eduflex.target_skills": len(future),
                    })

                with tracer.start_as_current_span("courses.load") as step:
                    if Config.COURSE_ORDER == "vector":
                        courses = ordered_courses_sql(future)
                    else:
                        courses = Course.query.order_by(Course.created_at.asc()).all()
                        courses = [course.to_dict() for course in courses]
                    set_attrs(step, **{"eduflex.courses": len(courses),
                                       "eduflex.course_order": Config.COURSE_ORDER})

                if Config.COURSE_LEVELS == "demote":
                    with tracer.start_as_current_span("courses.levels") as step:
                        learner = RANK.get(profile.get("level"))
                        courses = level_filter(courses, learner, stored_course_ranks(), "demote")
                        set_attrs(step, **{"eduflex.learner_level": profile.get("level") or "unknown"})

                with tracer.start_as_current_span("path.build") as step:
                    trajectory, insight = build_trajectory(current, future, courses)
                    set_attrs(step, **{
                        "eduflex.path_length": len(trajectory),
                        "eduflex.skills_covered": len(insight["skills_covered"]),
                        "eduflex.skills_missing": len(insight.get("skills_missing", [])),
                    })

                agent_response = {
                    "title": title,
                    "description": description,
                    "current_skills": current,
                    "target_skills": future,
                    "trajectory": trajectory,
                    "skills_covered": insight["skills_covered"],
                    "skills_missing": insight.get("skills_missing", [])
                }
            else:
                set_attrs(span, **{"eduflex.outcome": "profile_failed"})
                span.set_status(Status(StatusCode.ERROR, "profile extraction failed"))
                return jsonify({"msg": "Failed to generate the profile"}), 500

        except Exception as e:
            traceback.print_exc()
            print(e)
            set_attrs(span, **{"eduflex.outcome": "error"})
            span.record_exception(e)
            span.set_status(Status(StatusCode.ERROR, type(e).__name__))
            return jsonify({"msg": f"Agent failed to generate the profile"}), 500

        # 3. Save Assistant Response in PostgreSQL
        with tracer.start_as_current_span("db.save_message"):
            assistant_chat = ChatMessage(
                role='assistant', content=json.dumps(agent_response))
            db.session.add(assistant_chat)
            db.session.commit()

        set_attrs(span, **{
            "eduflex.outcome": "ok",
            "eduflex.path_length": len(trajectory),
        })
        set_content(span, "eduflex.output", json.dumps(agent_response))
        return jsonify(agent_response), 200


@routes_bp.route('/generate/skills', methods=['POST'])
@limiter.limit("20 per minute")
def generate_skills():
    """Generate list of skills for a given course descrption"""
    data = request.get_json() or {}
    description = data.get('description')
    title = data.get('label')
    difficulty = data.get('difficulty')

    if not description or not title:
        return jsonify({"error": "Missing 'description' and 'title' of the course"}), 400

    # 1. Store User Message in Db
    user_chat = ChatMessage(
        role='user', content=title
    )
    db.session.add(user_chat)
    db.session.commit()

    # 2. Run Agent Executor
    try:
        llm = get_llm_client()
        pipeline = SkillPipeline(llm)

        agent_response = pipeline.run(
            title=title, description=description, difficulty=difficulty)

        if not agent_response:
            return jsonify({"error": "Failed to generate the skills"}), 500

    except Exception as e:
        return jsonify({"error": f"Agent failed execution: {str(e)}"}), 500

    # 3. Save Assistant Response in PostgreSQL
    assistant_chat = ChatMessage(
        role='assistant', content=json.dumps(agent_response))
    db.session.add(assistant_chat)
    db.session.commit()

    return jsonify(agent_response), 200


@routes_bp.route('/profile/generate/skills', methods=['POST'])
@limiter.limit("20 per minute")
def profile_generate_skills():
    """Generate list of skills for a given profile descrption"""
    data = request.get_json() or {}
    description = data.get('description')
    title = data.get('label')

    if not description or not title:
        return jsonify({"error": "Missing 'description' and 'title' of the profile"}), 400

    # 1. Store User Message in Db
    user_chat = ChatMessage(
        role='user', content=title
    )
    db.session.add(user_chat)
    db.session.commit()

    # 2. Run Agent Executor
    try:
        llm = get_llm_client()
        pipeline = ProfileSkillPipeline(llm)

        agent_response = pipeline.run(
            title=title, description=description)

        if not agent_response:
            return jsonify({"error": "Failed to generate the skills"}), 500

    except Exception as e:
        return jsonify({"error": f"Agent failed execution: {str(e)}"}), 500

    # 3. Save Assistant Response in PostgreSQL
    assistant_chat = ChatMessage(
        role='assistant', content=json.dumps(agent_response))
    db.session.add(assistant_chat)
    db.session.commit()

    return jsonify(agent_response), 200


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
    except Exception as e:
        return jsonify({"msg": f"Invalid JSON format: {str(e)}"}), 400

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
            warnings.append(
                f"Profile at index {index} failed to save: {str(e)}")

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
        return jsonify({"error": "Profile update failed", "details": str(e)}), 500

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

    db.session.delete(profile)

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Profile deletion failed", "details": str(e)}), 500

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
        user_id=user["id"],
        is_public=is_public
    )
    db.session.add(course)
    db.session.commit()
    _refresh_embedding(course)
    _set_level(course, data.get('difficulty'))

    return jsonify(_with_difficulty([course])[0]), 201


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
        return jsonify({"error": "Course update failed", "details": str(e)}), 500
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

    db.session.delete(course)

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Course deletion failed", "details": str(e)}), 500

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

    return jsonify(path.to_dict()), 200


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
    data = request.get_json() or {}
    if 'is_public' in data:
        path.is_public = bool(data['is_public'])
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "Publishing path failed", "details": str(e)}), 500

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

    db.session.delete(path)

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Path deletion failed", "details": str(e)}), 500

    return jsonify({
        "status": "success",
        "message": f"Path with ID {path_id} has been permanently deleted."
    }), 200
