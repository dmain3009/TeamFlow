from sqlalchemy import or_, select
from sqlalchemy.orm import Query, Session

from app.models.models import Project, ProjectMember, Task, Team, User
from app.schemas.enums import ProjectMemberRole, UserRole


def _accessible_project_ids(db: Session, user: User) -> list[int]:
    return [
        row[0]
        for row in db.query(ProjectMember.project_id).filter(ProjectMember.user_id == user.id).all()
    ]


def user_has_project_access(db: Session, user: User, project_id: int) -> bool:
    if user.role == UserRole.admin:
        return True
    if db.get(Project, project_id) is None:
        return False
    membership = (
        db.query(ProjectMember)
        .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == user.id)
        .first()
    )
    return membership is not None


def user_can_manage_project(db: Session, user: User, project_id: int) -> bool:
    if user.role == UserRole.admin:
        return True
    membership = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user.id,
            ProjectMember.role == ProjectMemberRole.manager,
        )
        .first()
    )
    return membership is not None


def user_can_view_task(db: Session, user: User, task_id: int) -> bool:
    if user.role == UserRole.admin:
        return True

    task = db.get(Task, task_id)
    if task is None:
        return False

    if task.assignee_id == user.id:
        return True

    team = db.get(Team, task.team_id)
    if team is None:
        return False

    return user_has_project_access(db, user, team.project_id)


def user_can_change_task_status(db: Session, user: User, task: Task) -> bool:
    if user.role == UserRole.admin:
        return True

    if user.role == UserRole.member:
        return task.assignee_id == user.id

    team = db.get(Team, task.team_id)
    if team is None:
        return False

    return user_can_manage_project(db, user, team.project_id)


def filter_projects_query(db: Session, user: User, query: Query) -> Query:
    if user.role == UserRole.admin:
        return query

    project_ids = _accessible_project_ids(db, user)
    if not project_ids:
        return query.filter(Project.id == -1)
    return query.filter(Project.id.in_(project_ids))


def filter_teams_query(db: Session, user: User, query: Query) -> Query:
    if user.role == UserRole.admin:
        return query

    project_ids = _accessible_project_ids(db, user)
    if not project_ids:
        return query.filter(Team.id == -1)
    return query.filter(Team.project_id.in_(project_ids))


def filter_sprints_query(db: Session, user: User, query) -> Query:
    from app.models.models import Sprint

    if user.role == UserRole.admin:
        return query

    project_ids = _accessible_project_ids(db, user)
    if not project_ids:
        return query.filter(Sprint.id == -1)
    return query.filter(Sprint.project_id.in_(project_ids))


def filter_tasks_query(db: Session, user: User, query: Query) -> Query:
    if user.role == UserRole.admin:
        return query

    project_ids = _accessible_project_ids(db, user)
    team_ids_subq = select(Team.id).where(Team.project_id.in_(project_ids)) if project_ids else select(Team.id).where(False)

    return query.filter(
        or_(
            Task.assignee_id == user.id,
            Task.team_id.in_(team_ids_subq),
        )
    )


def user_can_manage_team(db: Session, user: User, team_id: int) -> bool:
    team = db.get(Team, team_id)
    if team is None:
        return False
    return user_can_manage_project(db, user, team.project_id)
