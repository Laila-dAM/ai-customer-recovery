
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import Automation, Conversation, FollowUp, Lead, User
from app.schemas.follow_ups import (
    FollowUpCreate,
    FollowUpResponse,
    FollowUpUpdate,
)


router = APIRouter(
    prefix="/follow-ups",
    tags=["Follow-ups"],
)


ALLOWED_STATUS_TRANSITIONS = {
    "PENDING": {"SCHEDULED", "CANCELLED", "FAILED"},
    "SCHEDULED": {"SENDING", "CANCELLED", "FAILED"},
    "SENDING": {"SENT", "FAILED"},
    "SENT": {"RESPONDED"},
    "RESPONDED": set(),
    "CANCELLED": set(),
    "FAILED": set(),
}


def get_company_follow_up(
    follow_up_id: int,
    company_id: int,
    db: Session,
) -> FollowUp:
    statement = (
        select(FollowUp)
        .join(
            Automation,
            FollowUp.automation_id == Automation.id,
        )
        .where(
            FollowUp.id == follow_up_id,
            Automation.company_id == company_id,
        )
    )

    follow_up = db.scalar(statement)

    if follow_up is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Follow-up not found",
        )

    return follow_up


def validate_status_transition(
    current_status: str,
    new_status: str,
) -> None:
    if current_status == new_status:
        return

    allowed_statuses = ALLOWED_STATUS_TRANSITIONS.get(
        current_status,
        set(),
    )

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Invalid follow-up status transition: "
                f"{current_status} -> {new_status}"
            ),
        )


@router.post(
    "",
    response_model=FollowUpResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_follow_up(
    follow_up_data: FollowUpCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    automation = db.scalar(
        select(Automation).where(
            Automation.id == follow_up_data.automation_id,
            Automation.company_id == current_user.company_id,
        )
    )

    if automation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Automation not found",
        )

    if automation.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Follow-ups can only be created for active automations",
        )

    lead = db.scalar(
        select(Lead).where(
            Lead.id == follow_up_data.lead_id,
            Lead.company_id == current_user.company_id,
        )
    )

    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    conversation = db.scalar(
        select(Conversation).where(
            Conversation.id == follow_up_data.conversation_id,
            Conversation.company_id == current_user.company_id,
        )
    )

    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    if conversation.lead_id != lead.id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Conversation does not belong to the specified lead",
        )

    follow_up = FollowUp(
        automation_id=automation.id,
        lead_id=lead.id,
        conversation_id=conversation.id,
        attempt=follow_up_data.attempt,
        scheduled_at=follow_up_data.scheduled_at,
        status="PENDING",
    )

    db.add(follow_up)
    db.commit()
    db.refresh(follow_up)

    return follow_up


@router.get(
    "",
    response_model=list[FollowUpResponse],
)
def list_follow_ups(
    follow_up_status: str | None = Query(
        default=None,
        alias="status",
        pattern=(
            "^(PENDING|SCHEDULED|SENDING|SENT|"
            "RESPONDED|CANCELLED|FAILED)$"
        ),
    ),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(FollowUp)
        .join(
            Automation,
            FollowUp.automation_id == Automation.id,
        )
        .where(
            Automation.company_id == current_user.company_id,
        )
    )

    if follow_up_status is not None:
        statement = statement.where(
            FollowUp.status == follow_up_status,
        )

    statement = (
        statement
        .order_by(FollowUp.created_at.desc(), FollowUp.id.desc())
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()


@router.get(
    "/{follow_up_id}",
    response_model=FollowUpResponse,
)
def get_follow_up(
    follow_up_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_company_follow_up(
        follow_up_id,
        current_user.company_id,
        db,
    )


@router.patch(
    "/{follow_up_id}",
    response_model=FollowUpResponse,
)
def update_follow_up(
    follow_up_id: int,
    follow_up_data: FollowUpUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    follow_up = get_company_follow_up(
        follow_up_id,
        current_user.company_id,
        db,
    )

    update_data = follow_up_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one field must be provided",
        )

    for field, value in update_data.items():
        if value is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null",
            )

    if "scheduled_at" in update_data:
        if follow_up.status not in {"PENDING", "SCHEDULED"}:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Only pending or scheduled follow-ups "
                    "can be rescheduled"
                ),
            )

    new_status = update_data.get("status")

    if new_status is not None:
        validate_status_transition(
            current_status=follow_up.status,
            new_status=new_status,
        )

    for field, value in update_data.items():
        setattr(follow_up, field, value)

    db.commit()
    db.refresh(follow_up)

    return follow_up
