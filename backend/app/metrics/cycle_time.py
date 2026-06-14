from sqlalchemy.orm import Session

from app.metrics.common import iter_period_dates, tasks_query
from app.metrics.filters import MetricsContext
from app.models.models import Task, TaskStatusHistory
from app.schemas.enums import TaskStatus


def _cycle_hours_for_task(db: Session, task_id: int, completed_at) -> float | None:
    first_in_progress = (
        db.query(TaskStatusHistory)
        .filter(
            TaskStatusHistory.task_id == task_id,
            TaskStatusHistory.to_status == TaskStatus.in_progress,
        )
        .order_by(TaskStatusHistory.changed_at.asc())
        .first()
    )
    if first_in_progress is None or completed_at is None:
        return None
    delta = completed_at - first_in_progress.changed_at
    return max(delta.total_seconds() / 3600, 0)


def calculate_cycle_time(db: Session, ctx: MetricsContext) -> dict:
    done_tasks = (
        tasks_query(db, ctx)
        .filter(
            Task.status == TaskStatus.done,
            Task.completed_at.isnot(None),
            Task.completed_at >= ctx.period_start_dt,
            Task.completed_at <= ctx.period_end_dt,
        )
        .all()
    )

    hours_by_date: dict[str, list[float]] = {day.isoformat(): [] for day in iter_period_dates(ctx)}
    all_hours: list[float] = []

    for task in done_tasks:
        hours = _cycle_hours_for_task(db, task.id, task.completed_at)
        if hours is None:
            continue
        all_hours.append(hours)
        day_key = task.completed_at.date().isoformat()
        if day_key in hours_by_date:
            hours_by_date[day_key].append(hours)

    average_hours = round(sum(all_hours) / len(all_hours), 1) if all_hours else 0.0
    by_period = [
        {
            "date": day,
            "hours": round(sum(values) / len(values), 1) if values else 0.0,
        }
        for day, values in hours_by_date.items()
    ]

    return {"average_hours": average_hours, "by_period": by_period}
