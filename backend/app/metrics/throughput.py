from sqlalchemy.orm import Session

from app.metrics.common import iter_period_dates, tasks_query
from app.metrics.filters import MetricsContext
from app.models.models import Task
from app.schemas.enums import TaskStatus


def calculate_throughput(db: Session, ctx: MetricsContext) -> dict:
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

    by_date: dict[str, int] = {day.isoformat(): 0 for day in iter_period_dates(ctx)}
    for task in done_tasks:
        assert task.completed_at is not None
        day_key = task.completed_at.date().isoformat()
        if day_key in by_date:
            by_date[day_key] += 1

    return {
        "total": len(done_tasks),
        "by_period": [{"date": day, "count": count} for day, count in by_date.items()],
    }
