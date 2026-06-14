from sqlalchemy.orm import Session

from app.metrics.common import defects_query, tasks_query
from app.metrics.filters import MetricsContext
from app.models.models import Task
from app.schemas.enums import TaskStatus


def calculate_defect_density(db: Session, ctx: MetricsContext) -> dict:
    defects_count = defects_query(db, ctx).count()

    story_points_done = (
        tasks_query(db, ctx)
        .filter(
            Task.status == TaskStatus.done,
            Task.completed_at.isnot(None),
            Task.completed_at >= ctx.period_start_dt,
            Task.completed_at <= ctx.period_end_dt,
        )
        .with_entities(Task.story_points)
        .all()
    )
    sp_total = sum(row[0] or 0 for row in story_points_done)

    value = round(defects_count / sp_total, 2) if sp_total else None

    return {
        "value": value,
        "defects_count": defects_count,
        "story_points_done": sp_total,
    }
