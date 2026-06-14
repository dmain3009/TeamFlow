from sqlalchemy.orm import Session

from app.metrics.common import tasks_query
from app.metrics.filters import MetricsContext
from app.models.models import Task
from app.schemas.enums import TaskStatus


def calculate_backlog_health(db: Session, ctx: MetricsContext) -> dict:
    # Backlog health — снимок проекта/команды, не ограничивается sprint_id (PRD §6.9)
    health_ctx = MetricsContext(
        project_id=ctx.project_id,
        team_id=ctx.team_id,
        sprint_id=None,
        period_start=ctx.period_start,
        period_end=ctx.period_end,
        team_ids=ctx.team_ids,
        sprint=ctx.sprint,
    )
    base = tasks_query(db, health_ctx).filter(Task.status.in_([TaskStatus.backlog, TaskStatus.todo]))

    total_tasks = base.count()
    ready_tasks = base.filter(
        Task.assignee_id.isnot(None),
        Task.story_points.isnot(None),
        Task.sprint_id.isnot(None),
    ).count()

    percentage = round((ready_tasks / total_tasks) * 100, 1) if total_tasks else 0.0

    return {
        "percentage": percentage,
        "ready_tasks": ready_tasks,
        "total_tasks": total_tasks,
    }
