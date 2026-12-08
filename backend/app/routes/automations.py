
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import Automation, FollowUp, User
from app.schemas.automations import (
    AutomationCreate,
    AutomationResponse,
    AutomationStatus,
    AutomationUpdate,
)


router = APIRouter(
    prefix="/automations",
    tags=["Automations"],
)


ALLOWED_STATUS_TRANSITIONS = {
    "DRAFT": {"ACTIVE"},
    "ACTIVE": {"PAUSED", "DISABLED"},
    "PAUSED": {"ACTIVE"},
    "DISABLED": set(),
}


def get_company_automation(
    automation_id: int,
    company_id: int,
    db: Session,
) -> Automation:
    automation = (
        db.query(Automation)
        .filter(
            Automation.id == automation_id,
            Automation.company_id == company_id,
        )
        .first()
    )

    if automation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Automation not found",
        )

    return automation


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
                f"Invalid automation status transition: "
                f"{current_status} -> {new_status}"
            ),
        )


@router.post(
    "",
    response_model=AutomationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_automation(
    automation_data: AutomationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    automation = Automation(
        company_id=current_user.company_id,
        status="DRAFT",
        **automation_data.model_dump(),
    )

    db.add(automation)
    db.commit()
    db.refresh(automation)

    return automation


@router.get(
    "",
    response_model=list[AutomationResponse],
)
def list_automations(
    automation_status: AutomationStatus | None = Query(
        default=None,
        alias="status",
    ),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Automation).filter(
        Automation.company_id == current_user.company_id,
    )

    if automation_status is not None:
        query = query.filter(
            Automation.status == automation_status,
        )

    return (
        query.order_by(Automation.id)
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get(
    "/{automation_id}",
    response_model=AutomationResponse,
)
def get_automation(
    automation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_company_automation(
        automation_id,
        current_user.company_id,
        db,
    )


@router.patch(
    "/{automation_id}",
    response_model=AutomationResponse,
)
def update_automation(
    automation_id: int,
    automation_data: AutomationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    automation = get_company_automation(
        automation_id,
        current_user.company_id,
        db,
    )

    update_data = automation_data.model_dump(exclude_unset=True)

    # Validate all fields before modifying the automation.
    for field, value in update_data.items():
        if value is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null",
            )

    # Validate status transitions before applying any updates.
    new_status = update_data.get("status")

    if new_status is not None:
        validate_status_transition(
            current_status=automation.status,
            new_status=new_status,
        )

    # Apply validated updates.
    for field, value in update_data.items():
        setattr(automation, field, value)

    db.commit()
    db.refresh(automation)

    return automation


@router.delete(
    "/{automation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_automation(
    automation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    automation = get_company_automation(
        automation_id,
        current_user.company_id,
        db,
    )

    has_follow_ups = (
        db.query(FollowUp.id)
        .filter(
            FollowUp.automation_id == automation.id,
        )
        .first()
    )

    if has_follow_ups:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Automation cannot be deleted "
                "because it has follow-ups"
            ),
        )

    db.delete(automation)
    db.commit()
