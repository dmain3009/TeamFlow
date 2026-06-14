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

SPRINT_12_START = date(2026, 5, 29)
SPRINT_12_END = date(2026, 6, 11)


def reset_database() -> None:
    import app.models.models  # noqa: F401

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _dt(day_offset: int, hour: int = 10) -> datetime:
    base = datetime.combine(SPRINT_12_START, datetime.min.time())
    return base + timedelta(days=day_offset, hours=hour)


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


def seed_sprints(db) -> None:
    for sprint_id, project_id, name, start, end, status in [
        (1, 1, "Sprint 10", date(2026, 4, 1), date(2026, 4, 14), SprintStatus.completed),
        (2, 1, "Sprint 11", date(2026, 4, 15), date(2026, 4, 28), SprintStatus.completed),
        (3, 1, "Sprint 12", SPRINT_12_START, SPRINT_12_END, SprintStatus.active),
        (4, 2, "Sprint 3", date(2026, 5, 15), date(2026, 5, 28), SprintStatus.completed),
        (5, 2, "Sprint 4", date(2026, 6, 1), date(2026, 6, 14), SprintStatus.active),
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


def _add_history(
    db,
    task_id: int,
    transitions: list[tuple[TaskStatus | None, TaskStatus]],
    changed_by: int,
    start: datetime,
) -> None:
    for idx, (from_status, to_status) in enumerate(transitions):
        db.add(
            TaskStatusHistory(
                task_id=task_id,
                from_status=from_status,
                to_status=to_status,
                changed_by=changed_by,
                changed_at=start + timedelta(hours=idx * 6),
            )
        )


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


def seed_tasks(db, users: dict[str, int]) -> dict[str, int]:
    u = users
    title_to_id: dict[str, int] = {}
    next_id = 0

    def add_task(
        *,
        team_id: int,
        sprint_id: int | None,
        title: str,
        status: TaskStatus,
        story_points: int | None,
        assignee_id: int | None,
        task_id: int | None = None,
    ) -> int:
        nonlocal next_id
        tid = task_id if task_id is not None else (next_id := next_id + 1)
        if task_id is None and tid > next_id:
            next_id = tid

        completed_at = _dt(10, 15) if status == TaskStatus.done and sprint_id == 3 else None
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
            )
        )
        db.flush()
        title_to_id[title] = tid
        _add_history(
            db,
            tid,
            _history_for_status(status),
            assignee_id or u["marina@teamflow.local"],
            _dt(0 if status == TaskStatus.backlog else 1),
        )
        return tid

    # Sprint 12 — ровно 27 задач (PRD §11.4)
    sprint12: list[tuple[str, TaskStatus, int, int, int | None, int | None]] = [
        # title, status, sp, team_id, assignee, explicit_id
        ("S12 Backlog #1", TaskStatus.backlog, 5, 1, u["dmitry@teamflow.local"], None),
        ("S12 Backlog #2", TaskStatus.backlog, 5, 1, u["anna@teamflow.local"], None),
        ("S12 Backlog #3", TaskStatus.backlog, 5, 2, u["sergey@teamflow.local"], None),
        ("S12 Backlog #4", TaskStatus.backlog, 3, 2, u["anna@teamflow.local"], None),
        ("S12 Backlog #5", TaskStatus.backlog, 3, 1, u["sergey@teamflow.local"], None),
        ("Task workflow", TaskStatus.todo, 3, 1, u["dmitry@teamflow.local"], None),
        ("JWT refresh token research", TaskStatus.todo, 3, 1, u["dmitry@teamflow.local"], 42),
        ("S12 Todo #3", TaskStatus.todo, 3, 1, u["anna@teamflow.local"], None),
        ("S12 Todo #4", TaskStatus.todo, 3, 1, u["sergey@teamflow.local"], None),
        ("S12 Todo #5", TaskStatus.todo, 3, 2, u["anna@teamflow.local"], None),
        ("S12 Todo #6", TaskStatus.todo, 1, 2, u["sergey@teamflow.local"], None),
        ("Dashboard chart", TaskStatus.in_progress, 5, 2, u["anna@teamflow.local"], None),
        ("S12 Progress #2", TaskStatus.in_progress, 3, 1, u["dmitry@teamflow.local"], None),
        ("S12 Progress #3", TaskStatus.in_progress, 3, 1, u["sergey@teamflow.local"], None),
        ("S12 Progress #4", TaskStatus.in_progress, 2, 1, u["anna@teamflow.local"], None),
        ("WIP indicator", TaskStatus.in_review, 3, 2, u["sergey@teamflow.local"], None),
        ("S12 Review #2", TaskStatus.in_review, 2, 1, u["dmitry@teamflow.local"], None),
        ("S12 Review #3", TaskStatus.in_review, 3, 1, u["anna@teamflow.local"], None),
        ("S12 Blocked #1", TaskStatus.blocked, 3, 1, u["dmitry@teamflow.local"], None),
        ("Auth module", TaskStatus.done, 5, 1, u["dmitry@teamflow.local"], None),
        ("API pagination", TaskStatus.done, 3, 1, u["sergey@teamflow.local"], None),
        ("Export CSV", TaskStatus.done, 5, 2, u["anna@teamflow.local"], None),
        ("Sprint activation", TaskStatus.done, 5, 1, u["dmitry@teamflow.local"], None),
        ("S12 Done #5", TaskStatus.done, 5, 1, u["sergey@teamflow.local"], None),
        ("S12 Done #6", TaskStatus.done, 3, 1, u["anna@teamflow.local"], None),
        ("S12 Done #7", TaskStatus.done, 3, 2, u["sergey@teamflow.local"], None),
        ("S12 Done #8", TaskStatus.done, 5, 2, u["anna@teamflow.local"], None),
    ]
    for title, status, sp, team_id, assignee, explicit_id in sprint12:
        add_task(
            team_id=team_id,
            sprint_id=3,
            title=title,
            status=status,
            story_points=sp,
            assignee_id=assignee,
            task_id=explicit_id,
        )

    # Дополнительные задачи вне Sprint 12 (35+ всего)
    extras = [
        (1, 1, "Sprint 10 API baseline", TaskStatus.done, 8, u["dmitry@teamflow.local"]),
        (1, 1, "Sprint 10 metrics stub", TaskStatus.done, 5, u["anna@teamflow.local"]),
        (2, 2, "Sprint 11 UI layout", TaskStatus.done, 5, u["sergey@teamflow.local"]),
        (2, 2, "Sprint 11 login page", TaskStatus.done, 3, u["anna@teamflow.local"]),
        (1, None, "Platform backlog grooming", TaskStatus.backlog, 5, None),
        (3, 5, "iOS Sprint 4 onboarding", TaskStatus.in_progress, 5, u["elena@teamflow.local"]),
        (3, 5, "iOS Sprint 4 push notifications", TaskStatus.todo, 3, u["pavel@teamflow.local"]),
        (3, 4, "iOS Sprint 3 release", TaskStatus.done, 8, u["elena@teamflow.local"]),
        (3, None, "iOS tech debt cleanup", TaskStatus.backlog, 2, u["pavel@teamflow.local"]),
        (2, None, "Design system tokens", TaskStatus.backlog, 3, u["anna@teamflow.local"]),
    ]
    for team_id, sprint_id, title, status, sp, assignee in extras:
        add_task(
            team_id=team_id,
            sprint_id=sprint_id,
            title=title,
            status=status,
            story_points=sp,
            assignee_id=assignee,
        )

    db.flush()
    return title_to_id


def seed_defects(db, title_to_id: dict[str, int]) -> None:
    for idx, (task_title, severity, defect_status) in enumerate(
        [
            ("Auth module", DefectSeverity.high, DefectStatus.resolved),
            ("Dashboard chart", DefectSeverity.medium, DefectStatus.open),
            ("API pagination", DefectSeverity.low, DefectStatus.resolved),
            ("Task workflow", DefectSeverity.critical, DefectStatus.open),
            ("Export CSV", DefectSeverity.medium, DefectStatus.closed),
            ("WIP indicator", DefectSeverity.low, DefectStatus.open),
            ("Sprint activation", DefectSeverity.high, DefectStatus.resolved),
        ],
        start=1,
    ):
        resolved_at = _dt(8, 12) if defect_status in (DefectStatus.resolved, DefectStatus.closed) else None
        db.add(
            Defect(
                id=idx,
                task_id=title_to_id[task_title],
                title=f"Defect: {task_title}",
                description=f"Дефект в задаче {task_title}",
                severity=severity,
                status=defect_status,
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
        ("sprints", 5),
        ("tasks", max_task_id),
        ("task_status_history", max_history_id),
        ("defects", 7),
    ]:
        db.execute(
            text("INSERT OR REPLACE INTO sqlite_sequence (name, seq) VALUES (:name, :seq)"),
            {"name": name, "seq": seq},
        )


def verify_seed(db) -> None:
    sprint12 = db.get(Sprint, 3)
    assert sprint12 and sprint12.status == SprintStatus.active

    sprint12_count = db.query(Task).filter(Task.sprint_id == 3).count()
    assert sprint12_count == 27, f"Expected 27 tasks in Sprint 12, got {sprint12_count}"

    done_tasks = db.query(Task).filter(Task.sprint_id == 3, Task.status == TaskStatus.done).all()
    done_sp = sum(t.story_points or 0 for t in done_tasks)
    assert len(done_tasks) == 8, f"Expected 8 done tasks, got {len(done_tasks)}"
    assert done_sp == 34, f"Expected 34 done SP in Sprint 12, got {done_sp}"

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
        print(f"  Users: 8 | Projects: 2 | Teams: 3 | Sprints: 5")
        print(f"  Tasks: {db.query(Task).count()} | Defects: {db.query(Defect).count()}")
        print(f"  Sprint 12: active | tasks: 27 | done SP: {done_sp}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
