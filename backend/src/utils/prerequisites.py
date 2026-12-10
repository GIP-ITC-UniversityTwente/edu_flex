"""Shape of course.prerequisite_skills.

The matcher (build_trajectory) reads prerequisite_skills as a list of groups:
a learner meets a group when they have every skill in it, and a course when
they meet any one group. A flat list of strings is read character by
character, so such a course could never be recommended (F13).
"""


def as_prerequisite_groups(value):
    """Return prerequisite_skills as a list of groups.

    A flat list of strings becomes one group; a list of groups, an empty list
    and None are returned unchanged.
    """
    if value and all(isinstance(item, str) for item in value):
        return [list(value)]
    return value
