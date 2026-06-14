import math
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.models import Sprint, Task, Team, User
from app.schemas.enums import TaskStatus, UserRole
from app.schemas.schemas import (
    PaginatedResponse,
    TaskCreate,
    TaskResponse,
    TaskStatusChangeRequest,
    TaskStatusChangeResponse,
    TaskStatusHistoryResponse,
    TaskUpdate,
)
from app.services.access_service import (
    filter_tasks_query,
    user_can_change_task_status,
    user_can_manage_team,
    user_can_view_task,
    user_has_project_access,
)
from app.services.task_service import TaskWorkflowError, change_task_status, create_initial_status_history

router = APIRouter(prefix="/tasks", tags=["tasks"])


def paginate(query, page: int, page_size: int):
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    pages = max(1, math.ceil(total / page_size)) if page_size else 1
    return items, total, pages


@router.get("", response_model=PaginatedResponse[TaskResponse])
def list_tasks(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    project_id: int | None = Query(default=None),
    team_id: int | None = Query(default=None),
    sprint_id: int | None = Query(default=None),
    assignee_id: int | None = Query(default=None),
    status_filter: TaskStatus | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    query = db.query(Task).order_by(Task.id)
    if project_id is not None:
        query = query.join(Team).filter(Team.project_id == project_id)
    if team_id is not None:
        query = query.filter(Task.team_id == team_id)
    if sprint_id is not None:
        query = query.filter(Task.sprint_id == sprint_id)
    if assignee_id is not None:
        query = query.filter(Task.assignee_id == assignee_id)
    if status_filter is not None:
        query = query.filter(Task.status == status_filter)

    query = filter_tasks_query(db, current_user, query)
    items, total, pages = paginate(query, page, page_size)
    return PaginatedResponse[TaskResponse](
        items=[TaskResponse.model_validate(t) for t in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.role not in (UserRole.admin, UserRole.manager):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    team = db.get(Team, payload.team_id)
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    if not user_can_manage_team(db, current_user, payload.team_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    if payload.sprint_id is not None:
        sprint = db.get(Sprint, payload.sprint_id)
        if sprint is None or sprint.project_id != team.project_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")

    if payload.assignee_id is not None and db.get(User, payload.assignee_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignee not found")

    initial_status = TaskStatus.todo if payload.sprint_id else TaskStatus.backlog
    task = Task(
        team_id=payload.team_id,
        sprint_id=payload.sprint_id,
        title=payload.title,
        description=payload.description,
        story_points=payload.story_points,
        priority=payload.priority,
        assignee_id=payload.assignee_id,
        status=initial_status,
    )
    db.add(task)
    db.flush()
    create_initial_status_history(db, task, current_user)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if not user_can_view_task(db, current_user, task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if not user_can_manage_team(db, current_user, task.team_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    data = payload.model_dump(exclude_unset=True)
    if "sprint_id" in data and data["sprint_id"] is not None:
        team = db.get(Team, task.team_id)
        sprint = db.get(Sprint, data["sprint_id"])
        if sprint is None or team is None or sprint.project_id != team.project_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")
    if "assignee_id" in data and data["assignee_id"] is not None:
        if db.get(User, data["assignee_id"]) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignee not found")

    for key, value in data.items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if not user_can_manage_team(db, current_user, task.team_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    if task.status != TaskStatus.backlog:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Only backlog tasks can be deleted")

    db.delete(task)
    db.commit()


@router.patch("/{task_id}/status", response_model=TaskStatusChangeResponse)
def change_status(
    task_id: int,
    payload: TaskStatusChangeRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if not user_can_view_task(db, current_user, task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if not user_can_change_task_status(db, current_user, task):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    try:
        history = change_task_status(db, task, payload.status, current_user)
    except TaskWorkflowError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=exc.message) from exc

    db.commit()
    db.refresh(task)
    db.refresh(history)
    return TaskStatusChangeResponse(
        task=TaskResponse.model_validate(task),
        history_entry=TaskStatusHistoryResponse.model_validate(history),
    )


@router.get("/{task_id}/history", response_model=list[TaskStatusHistoryResponse])
def get_task_history(
    task_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if not user_can_view_task(db, current_user, task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    from app.models.models import TaskStatusHistory

    entries = (
        db.query(TaskStatusHistory)
        .filter(TaskStatusHistory.task_id == task_id)
        .order_by(TaskStatusHistory.changed_at)
        .all()
    )
    return [TaskStatusHistoryResponse.model_validate(e) for e in entries]
