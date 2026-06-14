import math
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.models import Project, Sprint, User
from app.schemas.enums import SprintStatus
from app.schemas.schemas import PaginatedResponse, SprintCreate, SprintResponse, SprintUpdate
from app.services.access_service import filter_sprints_query, user_can_manage_project, user_has_project_access

router = APIRouter(prefix="/sprints", tags=["sprints"])


def paginate(query, page: int, page_size: int):
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    pages = max(1, math.ceil(total / page_size)) if page_size else 1
    return items, total, pages


def validate_sprint_duration(start_date: date, end_date: date) -> None:
    days = (end_date - start_date).days
    if days < 7 or days > 28:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Sprint duration must be between 1 and 4 weeks (7-28 days)",
        )


@router.get("", response_model=PaginatedResponse[SprintResponse])
def list_sprints(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    project_id: int | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    query = db.query(Sprint).order_by(Sprint.id)
    query = filter_sprints_query(db, current_user, query)
    if project_id is not None:
        query = query.filter(Sprint.project_id == project_id)
    items, total, pages = paginate(query, page, page_size)
    return PaginatedResponse[SprintResponse](
        items=[SprintResponse.model_validate(s) for s in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.post("", response_model=SprintResponse, status_code=status.HTTP_201_CREATED)
def create_sprint(
    payload: SprintCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if not user_can_manage_project(db, current_user, payload.project_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    if db.get(Project, payload.project_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    validate_sprint_duration(payload.start_date, payload.end_date)

    sprint = Sprint(
        project_id=payload.project_id,
        name=payload.name,
        goal=payload.goal,
        start_date=payload.start_date,
        end_date=payload.end_date,
        status=SprintStatus.planned,
    )
    db.add(sprint)
    db.commit()
    db.refresh(sprint)
    return sprint


@router.get("/{sprint_id}", response_model=SprintResponse)
def get_sprint(
    sprint_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    sprint = db.get(Sprint, sprint_id)
    if sprint is None or not user_has_project_access(db, current_user, sprint.project_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")
    return sprint


@router.patch("/{sprint_id}", response_model=SprintResponse)
def update_sprint(
    sprint_id: int,
    payload: SprintUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    sprint = db.get(Sprint, sprint_id)
    if sprint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")
    if not user_can_manage_project(db, current_user, sprint.project_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    if sprint.status != SprintStatus.planned:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Only planned sprints can be edited")

    data = payload.model_dump(exclude_unset=True)
    start_date = data.get("start_date", sprint.start_date)
    end_date = data.get("end_date", sprint.end_date)
    validate_sprint_duration(start_date, end_date)

    for key, value in data.items():
        setattr(sprint, key, value)
    db.commit()
    db.refresh(sprint)
    return sprint


@router.post("/{sprint_id}/activate", response_model=SprintResponse)
def activate_sprint(
    sprint_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    sprint = db.get(Sprint, sprint_id)
    if sprint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")
    if not user_can_manage_project(db, current_user, sprint.project_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    if sprint.status != SprintStatus.planned:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Only planned sprints can be activated")

    active_sprints = (
        db.query(Sprint)
        .filter(Sprint.project_id == sprint.project_id, Sprint.status == SprintStatus.active)
        .all()
    )
    for active in active_sprints:
        active.status = SprintStatus.completed

    sprint.status = SprintStatus.active
    db.commit()
    db.refresh(sprint)
    return sprint


@router.post("/{sprint_id}/complete", response_model=SprintResponse)
def complete_sprint(
    sprint_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    sprint = db.get(Sprint, sprint_id)
    if sprint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")
    if not user_can_manage_project(db, current_user, sprint.project_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    if sprint.status != SprintStatus.active:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Only active sprints can be completed")

    sprint.status = SprintStatus.completed
    db.commit()
    db.refresh(sprint)
    return sprint
