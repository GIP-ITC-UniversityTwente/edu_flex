"""Progress on saved paths (D38): the courses the path's owner has finished."""
from src import db
from src.models.path_progress import PathProgress


def completed_courses(path_id: int) -> list[str]:
    """The titles ticked on a path, in path order; empty when nothing is ticked."""
    row = db.session.get(PathProgress, path_id)
    return list(row.completed_courses or []) if row else []


def set_completed_courses(path_id: int, titles: list[str]) -> None:
    """Replace the path's ticked titles. The caller commits."""
    row = db.session.get(PathProgress, path_id)
    if row is None:
        db.session.add(PathProgress(path_id=path_id, completed_courses=list(titles)))
    else:
        row.completed_courses = list(titles)
