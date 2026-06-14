"""Seed-данные для демо-сценария (PRD §11)."""

from datetime import date, datetime, timedelta

from sqlalchemy import text

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models.models import (
    Defect,
    Project,
    ProjectMember,
    Sprint,
    Task,
    TaskStatusHistory,
    Team,
    TeamMember,
    User,
)
from app.schemas.enums import (
    DefectSeverity,
    DefectStatus,
    ProjectMemberRole,
    ProjectStatus,
    SprintStatus,
    TaskPriority,
    TaskStatus,
    UserRole,
)

# Активный демо-спринт — 2 недели, «сейчас» (июнь 2026)
SPRINT_3_START = date(2026, 5, 29)
SPRINT_3_END = date(2026, 6, 11)
SPRINT_LENGTH_DAYS = 14

# Типичный cycle time (in progress → done): BE медленнее FE; iOS средний
CYCLE_HOURS = {1: 72, 2: 48, 3: 56}

# Улучшение процесса к активному спринту 3; без экстремальных множителей
SPRINT_CYCLE_FACTOR: dict[int, float] = {
    1: 1.45,
    2: 1.30,
    3: 0.90,
    4: 1.15,
    5: 1.05,
    6: 0.98,
    7: 0.92,
    8: 1.10,
    9: 0.88,
}

PLATFORM_VELOCITY: dict[int, dict[int, tuple[int, int]]] = {
    1: {1: (18, 16), 2: (9, 9)},
    2: {1: (8, 8), 2: (4, 4)},
    4: {1: (16, 10), 2: (9, 8)},
    5: {1: (16, 14), 2: (9, 9)},
    6: {1: (11, 13), 2: (7, 10)},
    7: {1: (11, 11), 2: (7, 7)},
}

IOS_VELOCITY: dict[int, tuple[int, int]] = {
    8: (10, 10),
    9: (8, 5),
}

BACKEND_DONE_NAMES = [
    "RBAC middleware",
    "REST API pagination",
    "Sprint lifecycle service",
    "Metrics export endpoint",
    "Task status transitions",
    "Database migrations",
    "JWT token validation",
    "Project members API",
]

FRONTEND_DONE_NAMES = [
    "Login page redesign",
    "Dashboard velocity chart",
    "Kanban board UI",
    "Export CSV modal",
    "WIP limit indicator",
    "Team filter component",
    "Sprint selector widget",
]

IOS_DONE_NAMES = [
    "Push notifications",
    "Onboarding flow",
    "Biometric login",
    "Offline sync",
    "App Store release build",
]

# Смещение дней внутри активного спринта 3 для правдоподобного CFD
SPRINT3_STATUS_DAY = {
    TaskStatus.backlog: 0,
    TaskStatus.todo: 1,
    TaskStatus.blocked: 4,
    TaskStatus.in_progress: 3,
    TaskStatus.in_review: 7,
    TaskStatus.done: 9,
}


def reset_database() -> None:
    import app.models.models  # noqa: F401

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _dt(day_offset: int, hour: int = 10) -> datetime:
    base = datetime.combine(SPRINT_3_START, datetime.min.time())
    return base + timedelta(days=day_offset, hours=hour)


def _sprint_dt(sprint: Sprint, day_offset: float, hour: int = 10) -> datetime:
    base = datetime.combine(sprint.start_date, datetime.min.time())
    whole_days = int(day_offset)
    extra_hours = int((day_offset - whole_days) * 24) + hour
    return base + timedelta(days=whole_days, hours=extra_hours)


def seed_users(db) -> dict[str, int]:
    users_spec = [
        (1, "admin@teamflow.local", "admin123", UserRole.admin, "Алексей Админов"),
        (2, "marina@teamflow.local", "manager123", UserRole.manager, "Марина Петрова"),
        (3, "ivan@teamflow.local", "manager123", UserRole.manager, "Иван Сидоров"),
        (4, "dmitry@teamflow.local", "member123", UserRole.member, "Дмитрий Козлов"),
        (5, "anna@teamflow.local", "member123", UserRole.member, "Анна Смирнова"),
        (6, "sergey@teamflow.local", "member123", UserRole.member, "Сергей Волков"),
        (7, "elena@teamflow.local", "member123", UserRole.member, "Елена Новикова"),
        (8, "pavel@teamflow.local", "member123", UserRole.member, "Павел Морозов"),
    ]
    email_to_id: dict[str, int] = {}
    for user_id, email, password, role, full_name in users_spec:
        db.add(
            User(
                id=user_id,
                email=email,
                password_hash=hash_password(password),
                full_name=full_name,
                role=role,
            )
        )
        email_to_id[email] = user_id
    db.flush()
    return email_to_id


def seed_projects_and_members(db, users: dict[str, int]) -> None:
    db.add(
        Project(
            id=1,
            name="TeamFlow Platform",
            description="Основная платформа управления командами",
            status=ProjectStatus.active,
        )
    )
    db.add(
        Project(
            id=2,
            name="Mobile App",
            description="Мобильное приложение TeamFlow",
            status=ProjectStatus.active,
        )
    )
    db.flush()

    members = [
        (1, users["marina@teamflow.local"], ProjectMemberRole.manager),
        (1, users["dmitry@teamflow.local"], ProjectMemberRole.member),
        (1, users["anna@teamflow.local"], ProjectMemberRole.member),
        (1, users["sergey@teamflow.local"], ProjectMemberRole.member),
        (2, users["ivan@teamflow.local"], ProjectMemberRole.manager),
        (2, users["elena@teamflow.local"], ProjectMemberRole.member),
        (2, users["pavel@teamflow.local"], ProjectMemberRole.member),
    ]
    for project_id, user_id, role in members:
        db.add(ProjectMember(project_id=project_id, user_id=user_id, role=role))
    db.flush()


def seed_teams(db, users: dict[str, int]) -> None:
    for team_id, project_id, name, description, wip in [
        (1, 1, "Backend Team", "API и бизнес-логика", 5),
        (2, 1, "Frontend Team", "React UI", 4),
        (3, 2, "iOS Team", "SwiftUI клиент", 3),
    ]:
        db.add(
            Team(
                id=team_id,
                project_id=project_id,
                name=name,
                description=description,
                wip_limit=wip,
            )
        )
    db.flush()

    for team_id, user_id in [
        (1, users["dmitry@teamflow.local"]),
        (1, users["anna@teamflow.local"]),
        (1, users["sergey@teamflow.local"]),
        (2, users["anna@teamflow.local"]),
        (2, users["sergey@teamflow.local"]),
        (3, users["elena@teamflow.local"]),
        (3, users["pavel@teamflow.local"]),
    ]:
        db.add(TeamMember(team_id=team_id, user_id=user_id))
    db.flush()


FIBONACCI_SP = [13, 8, 5, 3, 2, 1]


def _split_story_points(total: int) -> list[int]:
    parts: list[int] = []
    remaining = total
    for sp in FIBONACCI_SP:
        while remaining >= sp:
            parts.append(sp)
            remaining -= sp
    return parts


def _completed_at_in_sprint(sprint: Sprint, day_offset: int = 5, team_id: int = 1) -> datetime:
    if team_id == 2:
        day_offset = max(2, day_offset - 2)
    elif team_id == 3:
        day_offset = max(3, day_offset - 1)
    day = sprint.start_date + timedelta(days=day_offset)
    if day > sprint.end_date:
        day = sprint.end_date
    return datetime.combine(day, datetime.min.time().replace(hour=14))


def seed_sprints(db) -> None:
    # id 1→7: хронология по start_date; id=3 — активный (последний по календарю, без перекрытий)
    for sprint_id, project_id, name, start, end, status in [
        (1, 1, "Спринт 1", date(2026, 2, 20), date(2026, 3, 5), SprintStatus.completed),
        (2, 1, "Спринт 2", date(2026, 3, 6), date(2026, 3, 19), SprintStatus.completed),
        (4, 1, "Спринт 4", date(2026, 3, 20), date(2026, 4, 2), SprintStatus.completed),
        (5, 1, "Спринт 5", date(2026, 4, 3), date(2026, 4, 16), SprintStatus.completed),
        (6, 1, "Спринт 6", date(2026, 4, 17), date(2026, 4, 30), SprintStatus.completed),
        (7, 1, "Спринт 7", date(2026, 5, 1), date(2026, 5, 14), SprintStatus.completed),
        (3, 1, "Спринт 3", SPRINT_3_START, SPRINT_3_END, SprintStatus.active),
        (8, 2, "Sprint 3", date(2026, 5, 1), date(2026, 5, 14), SprintStatus.completed),
        (9, 2, "Sprint 4", date(2026, 5, 15), date(2026, 6, 11), SprintStatus.active),
    ]:
        db.add(
            Sprint(
                id=sprint_id,
                project_id=project_id,
                name=name,
                goal=f"Цель {name}",
                start_date=start,
                end_date=end,
                status=status,
            )
        )
    db.flush()


def _history_for_status(status: TaskStatus) -> list[tuple[TaskStatus | None, TaskStatus]]:
    return {
        TaskStatus.backlog: [(None, TaskStatus.backlog)],
        TaskStatus.todo: [(None, TaskStatus.backlog), (TaskStatus.backlog, TaskStatus.todo)],
        TaskStatus.in_progress: [
            (None, TaskStatus.backlog),
            (TaskStatus.backlog, TaskStatus.todo),
            (TaskStatus.todo, TaskStatus.in_progress),
        ],
        TaskStatus.in_review: [
            (None, TaskStatus.backlog),
            (TaskStatus.backlog, TaskStatus.todo),
            (TaskStatus.todo, TaskStatus.in_progress),
            (TaskStatus.in_progress, TaskStatus.in_review),
        ],
        TaskStatus.blocked: [
            (None, TaskStatus.backlog),
            (TaskStatus.backlog, TaskStatus.todo),
            (TaskStatus.todo, TaskStatus.blocked),
        ],
        TaskStatus.done: [
            (None, TaskStatus.backlog),
            (TaskStatus.backlog, TaskStatus.todo),
            (TaskStatus.todo, TaskStatus.in_progress),
            (TaskStatus.in_progress, TaskStatus.in_review),
            (TaskStatus.in_review, TaskStatus.done),
        ],
    }[status]


def _add_history(
    db,
    task_id: int,
    transitions: list[tuple[TaskStatus | None, TaskStatus]],
    changed_by: int,
    start: datetime,
    hours_step: int = 6,
) -> None:
    for idx, (from_status, to_status) in enumerate(transitions):
        db.add(
            TaskStatusHistory(
                task_id=task_id,
                from_status=from_status,
                to_status=to_status,
                changed_by=changed_by,
                changed_at=start + timedelta(hours=idx * hours_step),
            )
        )


def _add_history_timed(
    db,
    task_id: int,
    timed_transitions: list[tuple[TaskStatus | None, TaskStatus, datetime]],
    changed_by: int,
) -> None:
    for from_status, to_status, changed_at in timed_transitions:
        db.add(
            TaskStatusHistory(
                task_id=task_id,
                from_status=from_status,
                to_status=to_status,
                changed_by=changed_by,
                changed_at=changed_at,
            )
        )


def _demo_cycle_hours(team_id: int, sprint_id: int | None, task_id: int) -> float:
    base = CYCLE_HOURS.get(team_id, 48)
    factor = SPRINT_CYCLE_FACTOR.get(sprint_id or 0, 1.0)
    jitter = 0.92 + (task_id % 5) * 0.04
    hours = base * factor * jitter
    # Не длиннее 80% окна 2-недельного спринта (~9 рабочих дней)
    return min(hours, SPRINT_LENGTH_DAYS * 24 * 0.55)


def _add_task_history(
    db,
    task_id: int,
    status: TaskStatus,
    changed_by: int,
    team_id: int,
    sprint: Sprint | None,
    completed_at: datetime | None,
    sprint_day_offset: float | None = None,
) -> datetime:
    if status == TaskStatus.done and sprint is not None and completed_at is not None:
        cycle_h = _demo_cycle_hours(team_id, sprint.id, task_id)
        review_at = completed_at - timedelta(hours=max(cycle_h * 0.2, 6))
        progress_at = review_at - timedelta(hours=cycle_h * 0.6)
        todo_at = progress_at - timedelta(hours=12)
        backlog_at = todo_at - timedelta(hours=6)
        transitions = [
            (None, TaskStatus.backlog, backlog_at),
            (TaskStatus.backlog, TaskStatus.todo, todo_at),
            (TaskStatus.todo, TaskStatus.in_progress, progress_at),
            (TaskStatus.in_progress, TaskStatus.in_review, review_at),
            (TaskStatus.in_review, TaskStatus.done, completed_at),
        ]
        _add_history_timed(db, task_id, transitions, changed_by)
        return backlog_at

    if sprint is not None and sprint.id == 3:
        day = (
            sprint_day_offset
            if sprint_day_offset is not None
            else SPRINT3_STATUS_DAY.get(status, 1)
        )
        start = _sprint_dt(sprint, day)
        step = 4 if team_id == 2 else 6
        _add_history(db, task_id, _history_for_status(status), changed_by, start, hours_step=step)
        return start

    if sprint is not None:
        start = _sprint_dt(sprint, 1)
        step = 8 if team_id == 1 else 4
    else:
        start = _dt(1)
        step = 6

    _add_history(db, task_id, _history_for_status(status), changed_by, start, hours_step=step)
    return start


def seed_tasks(db, users: dict[str, int]) -> dict[str, int]:
    u = users
    title_to_id: dict[str, int] = {}
    next_id = 0
    name_counters: dict[int, int] = {1: 0, 2: 0, 3: 0}

    team_assignees: dict[int, list[int]] = {
        1: [u["dmitry@teamflow.local"], u["anna@teamflow.local"], u["sergey@teamflow.local"]],
        2: [u["anna@teamflow.local"], u["sergey@teamflow.local"]],
        3: [u["elena@teamflow.local"], u["pavel@teamflow.local"]],
    }

    def _pick_assignee(team_id: int, idx: int) -> int:
        members = team_assignees[team_id]
        return members[idx % len(members)]

    def _pick_done_title(team_id: int, idx: int) -> str:
        pools = {1: BACKEND_DONE_NAMES, 2: FRONTEND_DONE_NAMES, 3: IOS_DONE_NAMES}
        pool = pools[team_id]
        return pool[(idx - 1) % len(pool)]

    def add_task(
        *,
        team_id: int,
        sprint_id: int | None,
        title: str,
        status: TaskStatus,
        story_points: int | None,
        assignee_id: int | None,
        task_id: int | None = None,
        completed_at: datetime | None = None,
        sprint: Sprint | None = None,
        sprint_day_offset: float | None = None,
    ) -> int:
        nonlocal next_id
        tid = task_id if task_id is not None else (next_id := next_id + 1)
        if task_id is None and tid > next_id:
            next_id = tid

        if completed_at is None and status == TaskStatus.done and sprint_id == 3:
            completed_at = _completed_at_in_sprint(
                sprint_by_id[3], day_offset=9 if team_id == 1 else 6, team_id=team_id
            )

        sprint_obj = sprint if sprint is not None else (sprint_by_id.get(sprint_id) if sprint_id else None)
        if sprint_obj is not None and sprint_obj.id == 3:
            day = (
                sprint_day_offset
                if sprint_day_offset is not None
                else SPRINT3_STATUS_DAY.get(status, 1)
            )
            created_at = _sprint_dt(sprint_obj, day)
        elif sprint_obj is not None:
            created_at = _sprint_dt(sprint_obj, 1)
        else:
            created_at = _dt(1)

        db.add(
            Task(
                id=tid,
                team_id=team_id,
                sprint_id=sprint_id,
                title=title,
                description=f"Описание: {title}",
                story_points=story_points,
                priority=TaskPriority.medium,
                assignee_id=assignee_id,
                status=status,
                completed_at=completed_at,
                created_at=created_at,
            )
        )
        db.flush()
        title_to_id[title] = tid

        history_start = _add_task_history(
            db,
            tid,
            status,
            assignee_id or u["marina@teamflow.local"],
            team_id,
            sprint_obj,
            completed_at,
            sprint_day_offset=sprint_day_offset,
        )
        task_row = db.get(Task, tid)
        if task_row is not None:
            task_row.created_at = history_start
            db.flush()
        return tid

    def seed_velocity_sprint(
        sprint_id: int,
        sprint: Sprint,
        team_id: int,
        planned: int,
        actual: int,
    ) -> None:
        name_counters[team_id] += 1
        counter = name_counters[team_id]

        if actual <= planned:
            done_parts = _split_story_points(actual)
            remaining_parts = _split_story_points(planned - actual)
            for idx, sp in enumerate(done_parts, start=1):
                add_task(
                    team_id=team_id,
                    sprint_id=sprint_id,
                    title=_pick_done_title(team_id, counter + idx),
                    status=TaskStatus.done,
                    story_points=sp,
                    assignee_id=_pick_assignee(team_id, idx),
                    completed_at=_completed_at_in_sprint(sprint, day_offset=3 + idx, team_id=team_id),
                    sprint=sprint,
                )
            for idx, sp in enumerate(remaining_parts, start=1):
                add_task(
                    team_id=team_id,
                    sprint_id=sprint_id,
                    title=f"{'BE' if team_id == 1 else 'FE' if team_id == 2 else 'iOS'} S{sprint_id} carry #{idx}",
                    status=TaskStatus.todo,
                    story_points=sp,
                    assignee_id=_pick_assignee(team_id, idx + len(done_parts)),
                    sprint=sprint,
                )
        else:
            for idx, sp in enumerate(_split_story_points(planned), start=1):
                add_task(
                    team_id=team_id,
                    sprint_id=sprint_id,
                    title=_pick_done_title(team_id, counter + idx),
                    status=TaskStatus.done,
                    story_points=sp,
                    assignee_id=_pick_assignee(team_id, idx),
                    completed_at=_completed_at_in_sprint(sprint, day_offset=3 + idx, team_id=team_id),
                    sprint=sprint,
                )
            for idx, sp in enumerate(_split_story_points(actual - planned), start=1):
                add_task(
                    team_id=team_id,
                    sprint_id=None,
                    title=f"{'BE' if team_id == 1 else 'FE' if team_id == 2 else 'iOS'} S{sprint_id} extra #{idx}",
                    status=TaskStatus.done,
                    story_points=sp,
                    assignee_id=_pick_assignee(team_id, idx),
                    completed_at=_completed_at_in_sprint(sprint, day_offset=8 + idx, team_id=team_id),
                    sprint=sprint,
                )

    sprint_by_id = {s.id: s for s in db.query(Sprint).all()}

    for sprint_id, teams in PLATFORM_VELOCITY.items():
        sprint = sprint_by_id[sprint_id]
        for team_id, (planned, actual) in teams.items():
            seed_velocity_sprint(sprint_id, sprint, team_id, planned, actual)

    for sprint_id, (planned, actual) in IOS_VELOCITY.items():
        seed_velocity_sprint(sprint_id, sprint_by_id[sprint_id], 3, planned, actual)

    next_id = 99

    # Спринт 3: 27 задач, 8 done / 34 SP; committed planned ≈ 48 SP (без backlog)
    sprint12: list[tuple[str, TaskStatus, int, int, int | None, int | None]] = [
        ("S12 Backlog #1", TaskStatus.backlog, 3, 1, u["dmitry@teamflow.local"], None),
        ("S12 Backlog #2", TaskStatus.backlog, 3, 1, u["anna@teamflow.local"], None),
        ("S12 Backlog #3", TaskStatus.backlog, 3, 2, u["sergey@teamflow.local"], None),
        ("S12 Backlog #4", TaskStatus.backlog, 3, 2, None, None),
        ("S12 Backlog #5", TaskStatus.backlog, 3, 1, u["sergey@teamflow.local"], None),
        ("Task workflow", TaskStatus.todo, 3, 1, u["dmitry@teamflow.local"], None),
        ("JWT refresh token research", TaskStatus.todo, 3, 1, u["dmitry@teamflow.local"], 42),
        ("S12 Todo #3", TaskStatus.todo, 1, 1, u["anna@teamflow.local"], None),
        ("S12 Todo #4", TaskStatus.todo, 1, 1, u["sergey@teamflow.local"], None),
        ("S12 Todo #5", TaskStatus.todo, 1, 2, u["anna@teamflow.local"], None),
        ("S12 Todo #6", TaskStatus.todo, 1, 2, None, None),
        ("Dashboard chart", TaskStatus.in_progress, 3, 2, u["anna@teamflow.local"], None),
        ("S12 Progress #2", TaskStatus.in_progress, 1, 1, u["dmitry@teamflow.local"], None),
        ("S12 Progress #3", TaskStatus.in_progress, 1, 1, u["sergey@teamflow.local"], None),
        ("S12 Progress #4", TaskStatus.in_progress, 1, 1, u["anna@teamflow.local"], None),
        ("WIP indicator", TaskStatus.in_review, 1, 2, u["sergey@teamflow.local"], None),
        ("S12 Review #2", TaskStatus.in_review, 1, 1, u["dmitry@teamflow.local"], None),
        ("S12 Review #3", TaskStatus.in_review, 1, 1, u["anna@teamflow.local"], None),
        ("S12 Blocked #1", TaskStatus.blocked, 1, 1, u["dmitry@teamflow.local"], None),
        ("Auth module", TaskStatus.done, 5, 1, u["dmitry@teamflow.local"], None),
        ("API pagination", TaskStatus.done, 3, 1, u["sergey@teamflow.local"], None),
        ("Export CSV", TaskStatus.done, 5, 2, u["anna@teamflow.local"], None),
        ("Sprint activation", TaskStatus.done, 5, 1, u["dmitry@teamflow.local"], None),
        ("S12 Done #5", TaskStatus.done, 5, 1, u["sergey@teamflow.local"], None),
        ("S12 Done #6", TaskStatus.done, 3, 1, u["anna@teamflow.local"], None),
        ("S12 Done #7", TaskStatus.done, 3, 2, u["sergey@teamflow.local"], None),
        ("S12 Done #8", TaskStatus.done, 5, 2, u["anna@teamflow.local"], None),
    ]
    sprint3 = sprint_by_id[3]
    for idx, (title, status, sp, team_id, assignee, explicit_id) in enumerate(sprint12):
        day_offset = min(SPRINT_LENGTH_DAYS - 1, (idx * SPRINT_LENGTH_DAYS) // len(sprint12))
        completed_at = None
        if status == TaskStatus.done:
            completed_at = _completed_at_in_sprint(
                sprint3, day_offset=9 if team_id == 1 else 6, team_id=team_id
            )
        add_task(
            team_id=team_id,
            sprint_id=3,
            title=title,
            status=status,
            story_points=sp,
            assignee_id=assignee,
            task_id=explicit_id,
            completed_at=completed_at,
            sprint=sprint3,
            sprint_day_offset=day_offset,
        )

    extras = [
        (1, None, "Platform backlog grooming", TaskStatus.backlog, 5, u["dmitry@teamflow.local"]),
        (3, 9, "iOS Sprint 4 onboarding", TaskStatus.in_progress, 5, u["elena@teamflow.local"]),
        (3, 9, "iOS Sprint 4 push notifications", TaskStatus.todo, 3, u["pavel@teamflow.local"]),
        (3, None, "iOS tech debt cleanup", TaskStatus.backlog, 2, u["pavel@teamflow.local"]),
        (2, None, "Design system tokens", TaskStatus.backlog, 3, None),
    ]
    for team_id, sprint_id, title, status, sp, assignee in extras:
        sprint = sprint_by_id.get(sprint_id) if sprint_id else None
        add_task(
            team_id=team_id,
            sprint_id=sprint_id,
            title=title,
            status=status,
            story_points=sp,
            assignee_id=assignee,
            sprint=sprint,
        )

    db.flush()
    return title_to_id


def seed_defects(db, title_to_id: dict[str, int]) -> None:
    platform_defects = [
        ("Auth module", DefectSeverity.high, DefectStatus.resolved),
        ("Dashboard chart", DefectSeverity.medium, DefectStatus.open),
        ("API pagination", DefectSeverity.low, DefectStatus.resolved),
        ("Task workflow", DefectSeverity.critical, DefectStatus.open),
        ("Export CSV", DefectSeverity.medium, DefectStatus.closed),
        ("WIP indicator", DefectSeverity.low, DefectStatus.open),
        ("Sprint activation", DefectSeverity.high, DefectStatus.resolved),
    ]
    ios_defects = [
        ("Onboarding flow", DefectSeverity.low, DefectStatus.resolved),
        ("iOS Sprint 4 onboarding", DefectSeverity.medium, DefectStatus.open),
    ]

    defect_id = 0
    for task_title, severity, defect_status in platform_defects:
        defect_id += 1
        created_at = _dt(4 + defect_id, 9)
        resolved_at = _dt(8, 12) if defect_status in (DefectStatus.resolved, DefectStatus.closed) else None
        db.add(
            Defect(
                id=defect_id,
                task_id=title_to_id[task_title],
                title=f"Defect: {task_title}",
                description=f"Дефект в задаче {task_title}",
                severity=severity,
                status=defect_status,
                created_at=created_at,
                resolved_at=resolved_at,
            )
        )

    for task_title, severity, defect_status in ios_defects:
        if task_title not in title_to_id:
            continue
        defect_id += 1
        created_at = datetime.combine(date(2026, 6, 3), datetime.min.time().replace(hour=11))
        resolved_at = (
            datetime.combine(date(2026, 6, 5), datetime.min.time().replace(hour=15))
            if defect_status == DefectStatus.resolved
            else None
        )
        db.add(
            Defect(
                id=defect_id,
                task_id=title_to_id[task_title],
                title=f"Defect: {task_title}",
                description=f"Дефект в задаче {task_title}",
                severity=severity,
                status=defect_status,
                created_at=created_at,
                resolved_at=resolved_at,
            )
        )
    db.flush()


def update_sqlite_sequences(db) -> None:
    exists = db.execute(
        text("SELECT name FROM sqlite_master WHERE type='table' AND name='sqlite_sequence'")
    ).fetchone()
    if not exists:
        return

    max_task_id = db.query(Task.id).order_by(Task.id.desc()).limit(1).scalar() or 0
    max_history_id = db.query(TaskStatusHistory.id).order_by(TaskStatusHistory.id.desc()).limit(1).scalar() or 0
    for name, seq in [
        ("users", 8),
        ("projects", 2),
        ("teams", 3),
        ("sprints", 9),
        ("tasks", max_task_id),
        ("task_status_history", max_history_id),
        ("defects", 9),
    ]:
        db.execute(
            text("INSERT OR REPLACE INTO sqlite_sequence (name, seq) VALUES (:name, :seq)"),
            {"name": name, "seq": seq},
        )


def verify_seed(db) -> None:
    sprint3 = db.get(Sprint, 3)
    assert sprint3 and sprint3.status == SprintStatus.active
    assert sprint3.name == "Спринт 3"

    sprint3_count = db.query(Task).filter(Task.sprint_id == 3).count()
    assert sprint3_count == 27, f"Expected 27 tasks in Спринт 3, got {sprint3_count}"

    done_tasks = db.query(Task).filter(Task.sprint_id == 3, Task.status == TaskStatus.done).all()
    done_sp = sum(t.story_points or 0 for t in done_tasks)
    assert len(done_tasks) == 8, f"Expected 8 done tasks, got {len(done_tasks)}"
    assert done_sp == 34, f"Expected 34 done SP in Спринт 3, got {done_sp}"

    project1_sprints = db.query(Sprint).filter(Sprint.project_id == 1).count()
    assert project1_sprints == 7, f"Expected 7 sprints in project 1, got {project1_sprints}"

    total_tasks = db.query(Task).count()
    assert total_tasks >= 35, f"Expected 35+ tasks total, got {total_tasks}"


def run_seed() -> None:
    reset_database()
    db = SessionLocal()
    try:
        users = seed_users(db)
        seed_projects_and_members(db, users)
        seed_teams(db, users)
        seed_sprints(db)
        title_to_id = seed_tasks(db, users)
        seed_defects(db, title_to_id)
        update_sqlite_sequences(db)
        verify_seed(db)
        db.commit()
        done_sp = sum(
            t.story_points or 0
            for t in db.query(Task).filter(Task.sprint_id == 3, Task.status == TaskStatus.done).all()
        )
        print("Seed completed successfully.")
        print(f"  Users: 8 | Projects: 2 | Teams: 3 | Sprints: 9")
        print(f"  Tasks: {db.query(Task).count()} | Defects: {db.query(Defect).count()}")
        print(f"  Sprint 3: active | tasks: 27 | done SP: {done_sp}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
