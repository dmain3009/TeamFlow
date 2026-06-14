import csv
import io
import json
from datetime import date, datetime, timezone
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.metrics.backlog_health import calculate_backlog_health
from app.metrics.cfd import calculate_cfd
from app.metrics.common import tasks_query
from app.metrics.cycle_time import calculate_cycle_time
from app.metrics.defect_density import calculate_defect_density
from app.metrics.filters import resolve_metrics_context
from app.metrics.task_overview import calculate_task_overview
from app.metrics.throughput import calculate_throughput
from app.metrics.throughput_cycle_time import calculate_throughput_cycle_time
from app.metrics.velocity import calculate_velocity
from app.metrics.wip import calculate_wip
from app.models.models import User
from app.schemas.enums import UserRole
from app.schemas.schemas import DashboardMetricsResponse, MetricsFiltersResponse, TaskResponse

router = APIRouter(prefix="/metrics", tags=["metrics"])


def _build_dashboard(db: Session, ctx) -> DashboardMetricsResponse:
    return DashboardMetricsResponse(
        filters=MetricsFiltersResponse(
            project_id=ctx.project_id,
            team_id=ctx.team_id,
            sprint_id=ctx.sprint_id,
            from_date=ctx.period_start,
            to_date=ctx.period_end,
        ),
        task_overview=calculate_task_overview(db, ctx),
        velocity=calculate_velocity(db, ctx),
        backlog_health=calculate_backlog_health(db, ctx),
        throughput=calculate_throughput(db, ctx),
        cycle_time=calculate_cycle_time(db, ctx),
        throughput_cycle_time=calculate_throughput_cycle_time(db, ctx),
        cfd=calculate_cfd(db, ctx),
        wip=calculate_wip(db, ctx),
        defect_density=calculate_defect_density(db, ctx),
        generated_at=datetime.now(timezone.utc),
    )


def _flatten_metrics_for_csv(dashboard: DashboardMetricsResponse) -> list[dict[str, str]]:
    period = f"{dashboard.filters.from_date}..{dashboard.filters.to_date}"
    ts = dashboard.generated_at.isoformat()
    rows: list[dict[str, str]] = []

    def add(metric_name: str, value, unit: str) -> None:
        rows.append(
            {
                "metric_name": metric_name,
                "value": "" if value is None else str(value),
                "unit": unit,
                "period": period,
                "generated_at": ts,
            }
        )

    add("task_overview.completed", dashboard.task_overview.summary.completed, "tasks")
    add("task_overview.incomplete", dashboard.task_overview.summary.incomplete, "tasks")
    add("task_overview.blocked", dashboard.task_overview.summary.blocked, "tasks")
    add("task_overview.total", dashboard.task_overview.summary.total, "tasks")
    add("velocity.current", dashboard.velocity.current, "story_points")
    add("backlog_health.percentage", dashboard.backlog_health.percentage, "percent")
    add("backlog_health.ready_tasks", dashboard.backlog_health.ready_tasks, "tasks")
    add("backlog_health.total_tasks", dashboard.backlog_health.total_tasks, "tasks")
    add("throughput.total", dashboard.throughput.total, "tasks")
    add("cycle_time.average_hours", dashboard.cycle_time.average_hours, "hours")
    add("wip.current", dashboard.wip.current, "tasks")
    add("wip.limit", dashboard.wip.limit, "tasks")
    add("wip.utilization_percent", dashboard.wip.utilization_percent, "percent")
    add("defect_density.value", dashboard.defect_density.value, "defects_per_sp")
    add("defect_density.defects_count", dashboard.defect_density.defects_count, "defects")
    add("defect_density.story_points_done", dashboard.defect_density.story_points_done, "story_points")
    return rows


@router.get("/dashboard", response_model=DashboardMetricsResponse)
def get_dashboard(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    project_id: int = Query(...),
    team_id: int | None = Query(default=None),
    sprint_id: int | None = Query(default=None),
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
):
    ctx = resolve_metrics_context(
        db,
        current_user,
        project_id=project_id,
        team_id=team_id,
        sprint_id=sprint_id,
        from_date=from_date,
        to_date=to_date,
    )
    return _build_dashboard(db, ctx)


@router.get("/export")
def export_metrics(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.manager))],
    project_id: int = Query(...),
    format: Literal["csv", "json"] = Query(default="csv"),
    team_id: int | None = Query(default=None),
    sprint_id: int | None = Query(default=None),
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    include_tasks: bool = Query(default=False),
):
    ctx = resolve_metrics_context(
        db,
        current_user,
        project_id=project_id,
        team_id=team_id,
        sprint_id=sprint_id,
        from_date=from_date,
        to_date=to_date,
    )
    dashboard = _build_dashboard(db, ctx)
    export_date = dashboard.generated_at.date().isoformat()
    filename = f"teamflow_metrics_{export_date}.{format}"

    if format == "json":
        payload = dashboard.model_dump(mode="json", by_alias=True)
        payload["metadata"] = {
            "format": "json",
            "include_tasks": include_tasks,
            "exported_at": dashboard.generated_at.isoformat(),
        }
        if include_tasks:
            tasks = tasks_query(db, ctx).all()
            payload["tasks"] = [
                TaskResponse.model_validate(task).model_dump(mode="json") for task in tasks
            ]
        return Response(
            content=json.dumps(payload),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["metric_name", "value", "unit", "period", "generated_at"])
    writer.writeheader()
    writer.writerows(_flatten_metrics_for_csv(dashboard))
    return Response(
        content=buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
