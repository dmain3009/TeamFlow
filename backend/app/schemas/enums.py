from enum import StrEnum


class UserRole(StrEnum):
    admin = "admin"
    manager = "manager"
    member = "member"


class ProjectStatus(StrEnum):
    active = "active"
    archived = "archived"


class ProjectMemberRole(StrEnum):
    manager = "manager"
    member = "member"


class SprintStatus(StrEnum):
    planned = "planned"
    active = "active"
    completed = "completed"


class TaskStatus(StrEnum):
    backlog = "backlog"
    todo = "todo"
    in_progress = "in_progress"
    in_review = "in_review"
    blocked = "blocked"
    done = "done"


class TaskPriority(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class DefectSeverity(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class DefectStatus(StrEnum):
    open = "open"
    resolved = "resolved"
    closed = "closed"


FIBONACCI_STORY_POINTS: frozenset[int] = frozenset({1, 2, 3, 5, 8, 13})

ALLOWED_STATUS_TRANSITIONS: dict[TaskStatus, frozenset[TaskStatus]] = {
    TaskStatus.backlog: frozenset({TaskStatus.todo}),
    TaskStatus.todo: frozenset({TaskStatus.in_progress, TaskStatus.blocked}),
    TaskStatus.in_progress: frozenset({TaskStatus.in_review, TaskStatus.blocked}),
    TaskStatus.in_review: frozenset({TaskStatus.done, TaskStatus.in_progress}),
    TaskStatus.blocked: frozenset({TaskStatus.in_progress, TaskStatus.todo}),
    TaskStatus.done: frozenset(),
}
