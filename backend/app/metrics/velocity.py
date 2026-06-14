from datetime import datetime, time

from sqlalchemy.orm import Session

from app.metrics.common import sprints_for_charts
from app.metrics.filters import MetricsContext
from app.models.models import Sprint, Task
from app.schemas.enums import SprintStatus, TaskStatus


def _actual_for_sprint(db: Session, sprint: Sprint, team_ids: list[int]) -> int:
    if not team_ids:
        return 0

    start = datetime.combine(sprint.start_date, time.min)
    end = datetime.combine(sprint.end_date, time.max)

    rows = (
        db.query(Task.story_points)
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
    return sum(row[0] or 0 for row in rows)


def _planned_for_sprint(db: Session, sprint: Sprint, team_ids: list[int]) -> int:
    if not team_ids:
        return 0

    rows = (
        db.query(Task.story_points)
        .filter(
            Task.team_id.in_(team_ids),
            Task.sprint_id == sprint.id,
            Task.status != TaskStatus.backlog,
        )
        .all()
    )
    return sum(row[0] or 0 for row in rows)


def _enrich_history(planned: int, actual: int, actuals_so_far: list[int]) -> dict:
    """Derived series for enterprise-style velocity chart."""
    carry_over = planned - actual
    completed_pct = round(actual / planned * 100, 1) if planned > 0 else None
    window = actuals_so_far + [actual]
    avg_velocity = round(sum(window) / len(window), 1)
    return {
        "planned": planned,
        "actual": actual,
        "carry_over": carry_over,
        "completed_pct": completed_pct,
        "avg_velocity": avg_velocity,
    }


def calculate_velocity(db: Session, ctx: MetricsContext) -> dict:
    sprints = sprints_for_charts(db, ctx)

    history: list[dict] = []
    actuals_so_far: list[int] = []
    for sprint in sprints:
        planned = _planned_for_sprint(db, sprint, ctx.team_ids)
        actual = _actual_for_sprint(db, sprint, ctx.team_ids)
        item = {
            "sprint_id": sprint.id,
            "sprint_name": sprint.name,
            "start_date": sprint.start_date,
            "is_active": sprint.status == SprintStatus.active,
            **_enrich_history(planned, actual, actuals_so_far),
        }
        history.append(item)
        actuals_so_far.append(actual)

    if ctx.sprint is not None:
        current = _actual_for_sprint(db, ctx.sprint, ctx.team_ids)
    else:
        active = (
            db.query(Sprint)
            .filter(Sprint.project_id == ctx.project_id, Sprint.status == SprintStatus.active)
            .order_by(Sprint.id.asc())
            .first()
        )
        if active is not None:
            current = _actual_for_sprint(db, active, ctx.team_ids)
        elif history:
            current = history[-1]["actual"]
        else:
            current = 0

    return {"current": current, "history": history}
