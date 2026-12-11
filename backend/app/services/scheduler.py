
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Automation, FollowUp


ELIGIBLE_FOLLOW_UP_STATUSES = {
    "PENDING",
    "SCHEDULED",
}


def get_due_follow_ups(
    db: Session,
    reference_time: datetime | None = None,
) -> list[FollowUp]:
    """
    Return follow-ups that are due and belong to active automations.

    This function only retrieves eligible records.
    It does not change their status or send messages.
    """

    if reference_time is None:
        reference_time = datetime.now(timezone.utc)
    elif reference_time.tzinfo is None:
        reference_time = reference_time.replace(tzinfo=timezone.utc)
    else:
        reference_time = reference_time.astimezone(timezone.utc)

    statement = (
        select(FollowUp)
        .join(
            Automation,
            FollowUp.automation_id == Automation.id,
        )
        .where(
            FollowUp.status.in_(ELIGIBLE_FOLLOW_UP_STATUSES),
            FollowUp.scheduled_at <= reference_time,
            Automation.status == "ACTIVE",
        )
        .order_by(
            FollowUp.scheduled_at.asc(),
            FollowUp.id.asc(),
        )
    )

    return list(db.scalars(statement).all())
