from datetime import date, datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.enums import (
    DefectSeverity,
    DefectStatus,
    FIBONACCI_STORY_POINTS,
    ProjectMemberRole,
    ProjectStatus,
    SprintStatus,
    TaskPriority,
    TaskStatus,
    UserRole,
)

T = TypeVar("T")


class LoginRequest(BaseModel):
    email: str
    password: str


class UserBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: UserRole


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserBrief


class UserCreate(BaseModel):
    email: str
    full_name: str
    role: UserRole
    password: str = Field(min_length=8)


class UserUpdate(BaseModel):
    full_name: str | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int


class ProjectCreate(BaseModel):
    name: str
    description: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: ProjectStatus | None = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime


class ProjectMemberCreate(BaseModel):
    user_id: int
    role: ProjectMemberRole


class ProjectMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    user_id: int
    role: ProjectMemberRole
    joined_at: datetime
    user: UserBrief | None = None


class TeamCreate(BaseModel):
    project_id: int
    name: str
    description: str | None = None
    wip_limit: int | None = Field(default=None, ge=1)


class TeamUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    wip_limit: int | None = Field(default=None, ge=1)


class TeamResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    name: str
    description: str | None
    wip_limit: int | None
    created_at: datetime


class TeamMemberCreate(BaseModel):
    user_id: int


class TeamMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    team_id: int
    user_id: int
    joined_at: datetime
    user: UserBrief | None = None


class SprintCreate(BaseModel):
    project_id: int
    name: str
    goal: str | None = None
    start_date: date
    end_date: date


class SprintUpdate(BaseModel):
    name: str | None = None
    goal: str | None = None
    start_date: date | None = None
    end_date: date | None = None


class SprintResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    name: str
    goal: str | None
    start_date: date
    end_date: date
    status: SprintStatus
    created_at: datetime


class TaskCreate(BaseModel):
    team_id: int
    title: str
    description: str | None = None
    story_points: int | None = None
    priority: TaskPriority = TaskPriority.medium
    sprint_id: int | None = None
    assignee_id: int | None = None

    @field_validator("story_points")
    @classmethod
    def validate_story_points(cls, value: int | None) -> int | None:
        if value is not None and value not in FIBONACCI_STORY_POINTS:
            raise ValueError("story_points must be a Fibonacci value: 1, 2, 3, 5, 8, 13")
        return value


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    story_points: int | None = None
    priority: TaskPriority | None = None
    sprint_id: int | None = None
    assignee_id: int | None = None

    @field_validator("story_points")
    @classmethod
    def validate_story_points(cls, value: int | None) -> int | None:
        if value is not None and value not in FIBONACCI_STORY_POINTS:
            raise ValueError("story_points must be a Fibonacci value: 1, 2, 3, 5, 8, 13")
        return value


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    team_id: int
    sprint_id: int | None
    title: str
    description: str | None
    story_points: int | None
    priority: TaskPriority
    assignee_id: int | None
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None


class TaskStatusChangeRequest(BaseModel):
    status: TaskStatus


class TaskStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    from_status: TaskStatus | None
    to_status: TaskStatus
    changed_by: int
    changed_at: datetime


class TaskStatusChangeResponse(BaseModel):
    task: TaskResponse
    history_entry: TaskStatusHistoryResponse


class DefectCreate(BaseModel):
    task_id: int
    title: str
    description: str | None = None
    severity: DefectSeverity
    status: DefectStatus = DefectStatus.open


class DefectUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    severity: DefectSeverity | None = None
    status: DefectStatus | None = None


class DefectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    title: str
    description: str | None
    severity: DefectSeverity
    status: DefectStatus
    created_at: datetime
    resolved_at: datetime | None


class MetricsFiltersResponse(BaseModel):
    project_id: int
    team_id: int | None = None
    sprint_id: int | None = None
    from_date: date | None = Field(default=None, serialization_alias="from")
    to_date: date | None = Field(default=None, serialization_alias="to")

    model_config = ConfigDict(populate_by_name=True)


class VelocityHistoryItem(BaseModel):
    sprint_id: int
    sprint_name: str
    start_date: date
    is_active: bool
    planned: int
    actual: int
    carry_over: int
    completed_pct: float | None
    avg_velocity: float


class VelocityMetric(BaseModel):
    current: int
    history: list[VelocityHistoryItem]


class BacklogHealthMetric(BaseModel):
    percentage: float | None
    ready_tasks: int
    total_tasks: int


class ThroughputPeriodItem(BaseModel):
    date: str
    count: int


class ThroughputMetric(BaseModel):
    total: int
    by_period: list[ThroughputPeriodItem]


class CycleTimePeriodItem(BaseModel):
    date: str
    hours: float


class CycleTimeMetric(BaseModel):
    average_hours: float
    by_period: list[CycleTimePeriodItem]


class ThroughputCycleTimeHistoryItem(BaseModel):
    sprint_id: int
    sprint_name: str
    start_date: date
    is_active: bool
    throughput: int
    p75_cycle_time_days: float | None
    p75_cycle_time_rolling_4_days: float | None


class ThroughputCycleTimeMetric(BaseModel):
    history: list[ThroughputCycleTimeHistoryItem]


class CfdMetric(BaseModel):
    dates: list[str]
    series: dict[str, list[int]]


class WipMetric(BaseModel):
    current: int
    limit: int | None
    utilization_percent: float
    is_breached: bool


class DefectDensityMetric(BaseModel):
    value: float | None
    defects_count: int
    story_points_done: int


class TaskSummaryMetric(BaseModel):
    completed: int
    incomplete: int
    blocked: int
    total: int


class TaskCountByTeamItem(BaseModel):
    team_id: int
    team_name: str
    count: int


class TaskCountByStatusItem(BaseModel):
    status: TaskStatus
    count: int


class TaskCountByAssigneeItem(BaseModel):
    assignee_id: int | None
    assignee_name: str
    count: int


class TaskCompletionTrendItem(BaseModel):
    date: str
    count: int


class TaskOverviewMetric(BaseModel):
    summary: TaskSummaryMetric
    incomplete_by_team: list[TaskCountByTeamItem]
    by_status: list[TaskCountByStatusItem]
    open_by_assignee: list[TaskCountByAssigneeItem]
    completion_trend: list[TaskCompletionTrendItem]


class DashboardMetricsResponse(BaseModel):
    filters: MetricsFiltersResponse
    task_overview: TaskOverviewMetric
    velocity: VelocityMetric
    backlog_health: BacklogHealthMetric
    throughput: ThroughputMetric
    cycle_time: CycleTimeMetric
    throughput_cycle_time: ThroughputCycleTimeMetric
    cfd: CfdMetric
    wip: WipMetric
    defect_density: DefectDensityMetric
    generated_at: datetime


class MetricsExportMetadata(BaseModel):
    format: str
    include_tasks: bool
    exported_at: datetime


class MetricsExportResponse(DashboardMetricsResponse):
    metadata: MetricsExportMetadata
    tasks: list[TaskResponse] | None = None
