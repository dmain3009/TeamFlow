from collections import defaultdict
from datetime import timedelta

from sqlalchemy.orm import Session, joinedload

from app.metrics.common import tasks_query
from app.metrics.filters import MetricsContext
from app.models.models import Task
from app.schemas.enums import TaskStatus
from app.schemas.schemas import (
    TaskCompletionTrendItem,
    TaskCountByAssigneeItem,
    TaskCountByStatusItem,
    TaskCountByTeamItem,
    TaskOverviewMetric,
    TaskSummaryMetric,
)

OPEN_STATUSES = {
    TaskStatus.todo,
    TaskStatus.in_progress,
    TaskStatus.in_review,
    TaskStatus.blocked,
}


def _week_start(day):
    return day - timedelta(days=day.weekday())


def calculate_task_overview(db: Session, ctx: MetricsContext) -> TaskOverviewMetric:
    tasks = (
        tasks_query(db, ctx)
        .options(joinedload(Task.team), joinedload(Task.assignee))
        .all()
    )

    completed = sum(1 for task in tasks if task.status == TaskStatus.done)
    blocked = sum(1 for task in tasks if task.status == TaskStatus.blocked)
    total = len(tasks)
    incomplete = total - completed

    incomplete_by_team_map: dict[int, tuple[str, int]] = {}
    for task in tasks:
        if task.status == TaskStatus.done:
            continue
        team_id = task.team_id
        if team_id not in incomplete_by_team_map:
            incomplete_by_team_map[team_id] = (task.team.name, 0)
        name, count = incomplete_by_team_map[team_id]
        incomplete_by_team_map[team_id] = (name, count + 1)

    incomplete_by_team = [
        TaskCountByTeamItem(team_id=team_id, team_name=name, count=count)
        for team_id, (name, count) in sorted(
            incomplete_by_team_map.items(),
            key=lambda item: (-item[1][1], item[1][0]),
        )
    ]

    status_counts: dict[TaskStatus, int] = defaultdict(int)
    for task in tasks:
        status_counts[task.status] += 1

    by_status = [
        TaskCountByStatusItem(status=status, count=status_counts[status])
        for status in TaskStatus
        if status_counts[status] > 0
    ]

    assignee_map: dict[int | None, tuple[str, int]] = {}
    for task in tasks:
        if task.status not in OPEN_STATUSES:
            continue
        assignee_id = task.assignee_id
        if assignee_id not in assignee_map:
            label = task.assignee.full_name if task.assignee else "Не назначен"
            assignee_map[assignee_id] = (label, 0)
        name, count = assignee_map[assignee_id]
        assignee_map[assignee_id] = (name, count + 1)

    open_by_assignee = [
        TaskCountByAssigneeItem(assignee_id=assignee_id, assignee_name=name, count=count)
        for assignee_id, (name, count) in sorted(
            assignee_map.items(),
            key=lambda item: (-item[1][1], item[1][0]),
        )
    ]

    week_counts: dict[str, int] = defaultdict(int)
    period_start = _week_start(ctx.period_start)
    current = period_start
    while current <= ctx.period_end:
        week_counts[current.isoformat()] = 0
        current += timedelta(days=7)

    for task in tasks:
        if task.status != TaskStatus.done or task.completed_at is None:
            continue
        completed_day = task.completed_at.date()
        if completed_day < ctx.period_start or completed_day > ctx.period_end:
            continue
        week_key = _week_start(completed_day).isoformat()
        week_counts[week_key] += 1

    completion_trend = [
        TaskCompletionTrendItem(date=week_start, count=count)
        for week_start, count in sorted(week_counts.items())
    ]

    return TaskOverviewMetric(
        summary=TaskSummaryMetric(
            completed=completed,
            incomplete=incomplete,
            blocked=blocked,
            total=total,
        ),
        incomplete_by_team=incomplete_by_team,
        by_status=by_status,
        open_by_assignee=open_by_assignee,
        completion_trend=completion_trend,
    )
