from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.models import Task, TaskStatusHistory, User
from app.schemas.enums import ALLOWED_STATUS_TRANSITIONS, TaskStatus


class TaskWorkflowError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def validate_status_transition(from_status: TaskStatus, to_status: TaskStatus) -> None:
    allowed = ALLOWED_STATUS_TRANSITIONS.get(from_status, frozenset())
    if to_status not in allowed:
        raise TaskWorkflowError(f"Transition from {from_status.value} to {to_status.value} is not allowed")


def create_initial_status_history(db: Session, task: Task, user: User) -> TaskStatusHistory:
    entry = TaskStatusHistory(
        task_id=task.id,
        from_status=None,
        to_status=task.status,
        changed_by=user.id,
    )
    db.add(entry)
    return entry


def change_task_status(
    db: Session,
    task: Task,
    new_status: TaskStatus,
    user: User,
) -> TaskStatusHistory:
    validate_status_transition(task.status, new_status)

    history = TaskStatusHistory(
        task_id=task.id,
        from_status=task.status,
        to_status=new_status,
        changed_by=user.id,
    )
    task.status = new_status
    if new_status == TaskStatus.done:
        task.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.add(history)
    return history
