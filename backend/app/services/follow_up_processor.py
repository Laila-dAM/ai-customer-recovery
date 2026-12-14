
from datetime import datetime, timezone

from sqlalchemy import exists, select, update
from sqlalchemy.orm import Session

from app.models import (
    Automation,
    Conversation,
    FollowUp,
    Message,
)
from app.services.scheduler import get_due_follow_ups


def normalize_reference_time(
    reference_time: datetime | None = None,
) -> datetime:
    """
    Normalize a datetime value to UTC.
    """
    if reference_time is None:
        return datetime.now(timezone.utc)

    if reference_time.tzinfo is None:
        return reference_time.replace(tzinfo=timezone.utc)

    return reference_time.astimezone(timezone.utc)


def customer_has_replied(
    db: Session,
    follow_up: FollowUp,
) -> bool:
    """
    Check whether the customer replied after the follow-up was created.
    """
    statement = select(
        exists().where(
            Message.conversation_id == follow_up.conversation_id,
            Message.direction == "inbound",
            Message.created_at > follow_up.created_at,
        )
    )

    return bool(db.scalar(statement))


def can_process_follow_up(
    db: Session,
    follow_up: FollowUp,
) -> bool:
    """
    Check whether a follow-up is still eligible for processing.
    """
    automation = db.get(Automation, follow_up.automation_id)
    conversation = db.get(Conversation, follow_up.conversation_id)

    if automation is None or conversation is None:
        return False

    if automation.status != "ACTIVE":
        return False

    if conversation.status != "open":
        return False

    if customer_has_replied(db, follow_up):
        return False

    return True


def get_processable_follow_ups(
    db: Session,
    reference_time: datetime | None = None,
) -> list[FollowUp]:
    """
    Return due follow-ups that are still eligible for processing.

    This function does not change statuses or send messages.
    """
    reference_time = normalize_reference_time(reference_time)

    due_follow_ups = get_due_follow_ups(
        db=db,
        reference_time=reference_time,
    )

    processable_follow_ups: list[FollowUp] = []

    for follow_up in due_follow_ups:
        if can_process_follow_up(db, follow_up):
            processable_follow_ups.append(follow_up)

    return processable_follow_ups


def claim_follow_up(
    db: Session,
    follow_up_id: int,
    reference_time: datetime | None = None,
) -> FollowUp | None:
    """
    Atomically claim a due follow-up for processing.

    Returns the claimed follow-up or None if it is no longer eligible.
    """
    reference_time = normalize_reference_time(reference_time)

    active_automation = exists().where(
        Automation.id == FollowUp.automation_id,
        Automation.status == "ACTIVE",
    )

    open_conversation = exists().where(
        Conversation.id == FollowUp.conversation_id,
        Conversation.status == "open",
    )

    customer_replied = exists().where(
        Message.conversation_id == FollowUp.conversation_id,
        Message.direction == "inbound",
        Message.created_at > FollowUp.created_at,
    )

    statement = (
        update(FollowUp)
        .where(
            FollowUp.id == follow_up_id,
            FollowUp.status.in_(["PENDING", "SCHEDULED"]),
            FollowUp.scheduled_at <= reference_time,
            active_automation,
            open_conversation,
            ~customer_replied,
        )
        .values(status="SENDING")
        .execution_options(synchronize_session=False)
    )

    try:
        result = db.execute(statement)

        if result.rowcount != 1:
            db.rollback()
            return None

        db.commit()

        return db.get(FollowUp, follow_up_id)

    except Exception:
        db.rollback()
        raise


def mark_follow_up_as_sent(
    db: Session,
    follow_up_id: int,
    sent_at: datetime | None = None,
) -> FollowUp:
    """
    Mark a follow-up as successfully sent.

    Only follow-ups in SENDING status can be finalized.
    """
    sent_at = normalize_reference_time(sent_at)

    statement = (
        update(FollowUp)
        .where(
            FollowUp.id == follow_up_id,
            FollowUp.status == "SENDING",
        )
        .values(
            status="SENT",
            sent_at=sent_at,
        )
        .execution_options(synchronize_session=False)
    )

    try:
        result = db.execute(statement)

        if result.rowcount != 1:
            db.rollback()
            raise ValueError(
                "Follow-up not found or is not in SENDING status"
            )

        db.commit()

        return db.get(FollowUp, follow_up_id)

    except Exception:
        db.rollback()
        raise


def mark_follow_up_as_failed(
    db: Session,
    follow_up_id: int,
) -> FollowUp:
    """
    Mark a follow-up as failed.

    Only follow-ups in SENDING status can be marked as failed.
    """
    statement = (
        update(FollowUp)
        .where(
            FollowUp.id == follow_up_id,
            FollowUp.status == "SENDING",
        )
        .values(status="FAILED")
        .execution_options(synchronize_session=False)
    )

    try:
        result = db.execute(statement)

        if result.rowcount != 1:
            db.rollback()
            raise ValueError(
                "Follow-up not found or is not in SENDING status"
            )

        db.commit()

        return db.get(FollowUp, follow_up_id)

    except Exception:
        db.rollback()
        raise
