from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.models import Sprint, Team, User
from app.services.access_service import user_has_project_access


@dataclass
class MetricsContext:
    project_id: int
    team_id: int | None
    sprint_id: int | None
    period_start: date
    period_end: date
    team_ids: list[int]
    sprint: Sprint | None

    @property
    def period_start_dt(self) -> datetime:
        return datetime.combine(self.period_start, time.min)

    @property
    def period_end_dt(self) -> datetime:
        return datetime.combine(self.period_end, time.max)


def resolve_metrics_context(
    db: Session,
    user: User,
    *,
    project_id: int,
    team_id: int | None = None,
    sprint_id: int | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
) -> MetricsContext:
    if not user_has_project_access(db, user, project_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    teams_query = db.query(Team).filter(Team.project_id == project_id)
    if team_id is not None:
        team = db.get(Team, team_id)
        if team is None or team.project_id != project_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
        team_ids = [team_id]
    else:
        team_ids = [row[0] for row in teams_query.with_entities(Team.id).all()]

    sprint: Sprint | None = None
    if sprint_id is not None:
        sprint = db.get(Sprint, sprint_id)
        if sprint is None or sprint.project_id != project_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")
        period_start = sprint.start_date
        period_end = sprint.end_date
    else:
        today = date.today()
        if from_date is None and to_date is None:
            project_sprints = db.query(Sprint).filter(Sprint.project_id == project_id).all()
            if project_sprints:
                period_start = min(s.start_date for s in project_sprints)
                period_end = max(today, max(s.end_date for s in project_sprints))
            else:
                period_end = today
                period_start = period_end - timedelta(days=30)
        else:
            period_end = to_date or today
            period_start = from_date or (period_end - timedelta(days=30))
        if period_start > period_end:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="'from' must be before or equal to 'to'",
            )

    return MetricsContext(
        project_id=project_id,
        team_id=team_id,
        sprint_id=sprint_id,
        period_start=period_start,
        period_end=period_end,
        team_ids=team_ids,
        sprint=sprint,
    )
