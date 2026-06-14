import math
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.models import Defect, Task, Team, User
from app.schemas.enums import DefectStatus, UserRole
from app.schemas.schemas import DefectCreate, DefectResponse, DefectUpdate, PaginatedResponse
from app.services.access_service import user_can_manage_team, user_can_view_task

router = APIRouter(prefix="/defects", tags=["defects"])


def paginate(query, page: int, page_size: int):
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    pages = max(1, math.ceil(total / page_size)) if page_size else 1
    return items, total, pages


def filter_defects_query(db: Session, user: User, query):
    if user.role == UserRole.admin:
        return query

    from app.services.access_service import filter_tasks_query

    task_ids_subq = filter_tasks_query(db, user, db.query(Task.id)).subquery()
    return query.filter(Defect.task_id.in_(task_ids_subq))


@router.get("", response_model=PaginatedResponse[DefectResponse])
def list_defects(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    task_id: int | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    query = db.query(Defect).order_by(Defect.id)
    if task_id is not None:
        query = query.filter(Defect.task_id == task_id)
    query = filter_defects_query(db, current_user, query)
    items, total, pages = paginate(query, page, page_size)
    return PaginatedResponse[DefectResponse](
        items=[DefectResponse.model_validate(d) for d in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.post("", response_model=DefectResponse, status_code=status.HTTP_201_CREATED)
def create_defect(
    payload: DefectCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.role not in (UserRole.admin, UserRole.manager):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    task = db.get(Task, payload.task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if not user_can_manage_team(db, current_user, task.team_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    defect = Defect(
        task_id=payload.task_id,
        title=payload.title,
        description=payload.description,
        severity=payload.severity,
        status=payload.status,
    )
    if defect.status in (DefectStatus.resolved, DefectStatus.closed):
        defect.resolved_at = datetime.now(timezone.utc).replace(tzinfo=None)

    db.add(defect)
    db.commit()
    db.refresh(defect)
    return defect


@router.get("/{defect_id}", response_model=DefectResponse)
def get_defect(
    defect_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    defect = db.get(Defect, defect_id)
    if defect is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Defect not found")
    if not user_can_view_task(db, current_user, defect.task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Defect not found")
    return defect


@router.patch("/{defect_id}", response_model=DefectResponse)
def update_defect(
    defect_id: int,
    payload: DefectUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    defect = db.get(Defect, defect_id)
    if defect is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Defect not found")

    task = db.get(Task, defect.task_id)
    if task is None or not user_can_manage_team(db, current_user, task.team_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(defect, key, value)

    if defect.status in (DefectStatus.resolved, DefectStatus.closed) and defect.resolved_at is None:
        defect.resolved_at = datetime.now(timezone.utc).replace(tzinfo=None)

    db.commit()
    db.refresh(defect)
    return defect
