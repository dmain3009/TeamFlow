from sqlalchemy.orm import Session

from app.metrics.common import tasks_query
from app.metrics.filters import MetricsContext
from app.models.models import Task
from app.schemas.enums import TaskStatus


def calculate_backlog_health(db: Session, ctx: MetricsContext) -> dict:
    base = tasks_query(db, ctx).filter(Task.status.in_([TaskStatus.backlog, TaskStatus.todo]))

    total_tasks = base.count()
    ready_tasks = base.filter(
        Task.assignee_id.isnot(None),
        Task.story_points.isnot(None),
        Task.sprint_id.isnot(None),
    ).count()

    percentage = round((ready_tasks / total_tasks) * 100, 1) if total_tasks else None

    return {
        "percentage": percentage,
        "ready_tasks": ready_tasks,
        "total_tasks": total_tasks,
    }
