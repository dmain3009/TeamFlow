from datetime import datetime, time

from sqlalchemy.orm import Session

from app.metrics.filters import MetricsContext
from app.models.models import Sprint, Task
from app.schemas.enums import TaskStatus


def _velocity_for_sprint(db: Session, sprint: Sprint, team_ids: list[int]) -> int:
    if not team_ids:
        return 0

    start = datetime.combine(sprint.start_date, time.min)
    end = datetime.combine(sprint.end_date, time.max)

    rows = (
        db.query(Task.story_points)
        .filter(
            Task.team_id.in_(team_ids),
            Task.status == TaskStatus.done,
            Task.completed_at.isnot(None),
            Task.completed_at >= start,
            Task.completed_at <= end,
        )
        .all()
    )
    return sum(row[0] or 0 for row in rows)


def calculate_velocity(db: Session, ctx: MetricsContext) -> dict:
    sprints = (
        db.query(Sprint)
        .filter(Sprint.project_id == ctx.project_id)
        .order_by(Sprint.end_date.desc())
        .limit(6)
        .all()
    )
    sprints = list(reversed(sprints))

    history = [
        {
            "sprint_id": sprint.id,
            "sprint_name": sprint.name,
            "value": _velocity_for_sprint(db, sprint, ctx.team_ids),
        }
        for sprint in sprints
    ]

    if ctx.sprint is not None:
        current = _velocity_for_sprint(db, ctx.sprint, ctx.team_ids)
    elif history:
        current = history[-1]["value"]
    else:
        current = 0

    return {"current": current, "history": history}
