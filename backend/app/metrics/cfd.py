from sqlalchemy.orm import Session

from app.metrics.common import end_of_day, iter_period_dates, load_tasks_with_history, task_status_at
from app.metrics.filters import MetricsContext
from app.schemas.enums import TaskStatus


CFD_STATUSES = [
    TaskStatus.backlog,
    TaskStatus.todo,
    TaskStatus.in_progress,
    TaskStatus.in_review,
    TaskStatus.blocked,
    TaskStatus.done,
]


def calculate_cfd(db: Session, ctx: MetricsContext) -> dict:
    tasks = load_tasks_with_history(db, ctx)
    dates = [day.isoformat() for day in iter_period_dates(ctx)]
    series = {status.value: [] for status in CFD_STATUSES}

    for day in iter_period_dates(ctx):
        cutoff = end_of_day(day)
        for status in CFD_STATUSES:
            count = 0
            for task in tasks:
                status_at = task_status_at(task, cutoff, task.status_history)
                if status_at is None:
                    continue
                if status_at == status:
                    count += 1
            series[status.value].append(count)

    return {"dates": dates, "series": series}
