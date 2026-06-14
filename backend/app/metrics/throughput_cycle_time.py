from datetime import datetime, time
from statistics import quantiles

from sqlalchemy.orm import Session

from app.metrics.common import sprints_for_charts
from app.metrics.cycle_time import _cycle_hours_for_task
from app.metrics.filters import MetricsContext
from app.models.models import Sprint, Task
from app.schemas.enums import SprintStatus, TaskStatus

HOURS_PER_DAY = 24
ROLLING_SPRINTS = 4


def _p75(values: list[float]) -> float | None:
    if not values:
        return None
    if len(values) == 1:
        return round(values[0], 1)
    q = quantiles(values, n=4, method="inclusive")
    return round(q[2], 1)


def _done_tasks_in_sprint(db: Session, sprint: Sprint, team_ids: list[int]) -> list[Task]:
    if not team_ids:
        return []
    start = datetime.combine(sprint.start_date, time.min)
    end = datetime.combine(sprint.end_date, time.max)
    return (
        db.query(Task)
        .filter(
            Task.team_id.in_(team_ids),
            Task.sprint_id == sprint.id,
            Task.status == TaskStatus.done,
            Task.completed_at.isnot(None),
            Task.completed_at >= start,
            Task.completed_at <= end,
        )
        .all()
    )


def calculate_throughput_cycle_time(db: Session, ctx: MetricsContext) -> dict:
    sprints = sprints_for_charts(db, ctx)

    sprint_cycle_hours: list[list[float]] = []
    history: list[dict] = []

    for sprint in sprints:
        tasks = _done_tasks_in_sprint(db, sprint, ctx.team_ids)
        hours: list[float] = []
        for task in tasks:
            cycle_h = _cycle_hours_for_task(db, task.id, task.completed_at)
            if cycle_h is not None:
                hours.append(cycle_h)

        sprint_cycle_hours.append(hours)
        p75_hours = _p75(hours)
        history.append(
            {
                "sprint_id": sprint.id,
                "sprint_name": sprint.name,
                "start_date": sprint.start_date,
                "is_active": sprint.status == SprintStatus.active,
                "throughput": len(tasks),
                "p75_cycle_time_days": round(p75_hours / HOURS_PER_DAY, 1) if p75_hours is not None else None,
                "p75_cycle_time_rolling_4_days": None,
            }
        )

    for i, item in enumerate(history):
        window_hours: list[float] = []
        start_idx = max(0, i - (ROLLING_SPRINTS - 1))
        for j in range(start_idx, i + 1):
            window_hours.extend(sprint_cycle_hours[j])
        rolling_p75 = _p75(window_hours)
        item["p75_cycle_time_rolling_4_days"] = (
            round(rolling_p75 / HOURS_PER_DAY, 1) if rolling_p75 is not None else None
        )

    return {"history": history}
