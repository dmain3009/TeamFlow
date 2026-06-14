from sqlalchemy.orm import Session

from app.metrics.common import tasks_query
from app.metrics.filters import MetricsContext
from app.models.models import Task, Team
from app.schemas.enums import TaskStatus


def calculate_wip(db: Session, ctx: MetricsContext) -> dict:
    current = (
        tasks_query(db, ctx)
        .filter(Task.status == TaskStatus.in_progress)
        .count()
    )

    limit: int | None = None
    if ctx.team_id is not None:
        team = db.get(Team, ctx.team_id)
        limit = team.wip_limit if team else None
    else:
        teams = db.query(Team).filter(Team.id.in_(ctx.team_ids)).all()
        limits = [team.wip_limit for team in teams if team.wip_limit is not None]
        limit = sum(limits) if limits else None

    utilization_percent = round((current / limit) * 100, 1) if limit else 0.0
    is_breached = limit is not None and current > limit

    return {
        "current": current,
        "limit": limit,
        "utilization_percent": utilization_percent,
        "is_breached": is_breached,
    }
