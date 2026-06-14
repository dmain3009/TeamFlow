from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session, joinedload

from app.metrics.filters import MetricsContext
from app.models.models import Defect, Sprint, Task, TaskStatusHistory, Team
from app.schemas.enums import TaskStatus

HISTORY_SPRINT_LIMIT = 7


def sprints_for_charts(db: Session, ctx: MetricsContext) -> list[Sprint]:
    """Sprint scope for trend charts: selected sprint, or sprints overlapping the period."""
    if ctx.sprint is not None:
        return [ctx.sprint]

    overlapping = (
        db.query(Sprint)
        .filter(Sprint.project_id == ctx.project_id)
        .filter(Sprint.end_date >= ctx.period_start)
        .filter(Sprint.start_date <= ctx.period_end)
        .order_by(Sprint.start_date.asc(), Sprint.id.asc())
        .all()
    )
    if len(overlapping) > HISTORY_SPRINT_LIMIT:
        overlapping = overlapping[-HISTORY_SPRINT_LIMIT:]
    return overlapping


def tasks_query(db: Session, ctx: MetricsContext):
    query = (
        db.query(Task)
        .join(Team, Task.team_id == Team.id)
        .filter(Team.project_id == ctx.project_id)
    )
    if ctx.team_id is not None:
        query = query.filter(Task.team_id == ctx.team_id)
    elif ctx.team_ids:
        query = query.filter(Task.team_id.in_(ctx.team_ids))
    if ctx.sprint_id is not None:
        query = query.filter(Task.sprint_id == ctx.sprint_id)
    return query


def defects_query(db: Session, ctx: MetricsContext):
    query = (
        db.query(Defect)
        .join(Task, Defect.task_id == Task.id)
        .join(Team, Task.team_id == Team.id)
        .filter(Team.project_id == ctx.project_id)
        .filter(
            Defect.created_at >= ctx.period_start_dt,
            Defect.created_at <= ctx.period_end_dt,
        )
    )
    if ctx.team_id is not None:
        query = query.filter(Task.team_id == ctx.team_id)
    elif ctx.team_ids:
        query = query.filter(Task.team_id.in_(ctx.team_ids))
    if ctx.sprint_id is not None:
        query = query.filter(Task.sprint_id == ctx.sprint_id)
    return query


def task_status_at(task: Task, end_of_day: datetime, history: list[TaskStatusHistory]) -> TaskStatus | None:
    if end_of_day < task.created_at:
        return None
    relevant = [entry for entry in history if entry.changed_at <= end_of_day]
    if relevant:
        latest = max(relevant, key=lambda entry: (entry.changed_at, entry.id))
        return latest.to_status
    return TaskStatus.backlog


def iter_period_dates(ctx: MetricsContext) -> list[date]:
    dates: list[date] = []
    current = ctx.period_start
    while current <= ctx.period_end:
        dates.append(current)
        current += timedelta(days=1)
    return dates


def load_tasks_with_history(db: Session, ctx: MetricsContext) -> list[Task]:
    return tasks_query(db, ctx).options(joinedload(Task.status_history)).all()


def end_of_day(day: date) -> datetime:
    return datetime.combine(day, time.max)
