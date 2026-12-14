from collections.abc import Callable
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import FollowUp
from app.services.follow_up_processor import (
    claim_follow_up,
    get_processable_follow_ups,
    mark_follow_up_as_failed,
    mark_follow_up_as_sent,
)


def run_follow_up_processor(
    db: Session,
    reference_time: datetime | None = None,
    send_callback: Callable[[FollowUp], bool] | None = None,
) -> dict:
    """
    Coordinate the processing and sending of due follow-ups.

    The send_callback represents the future integration with an
    external messaging provider.

    If no callback is provided, follow-ups are only claimed and
    remain in the SENDING status.
    """

    follow_ups = get_processable_follow_ups(
        db=db,
        reference_time=reference_time,
    )

    total_processed = 0
    total_sent = 0
    total_failed = 0

    for follow_up in follow_ups:
        claimed_follow_up = claim_follow_up(
            db=db,
            follow_up_id=follow_up.id,
            reference_time=reference_time,
        )

        if claimed_follow_up is None:
            continue

        total_processed += 1

        if send_callback is None:
            continue

        try:
            send_succeeded = send_callback(claimed_follow_up)
        except Exception:
            send_succeeded = False

        if send_succeeded:
            mark_follow_up_as_sent(
                db=db,
                follow_up_id=claimed_follow_up.id,
            )
            total_sent += 1
        else:
            mark_follow_up_as_failed(
                db=db,
                follow_up_id=claimed_follow_up.id,
            )
            total_failed += 1

    return {
        "total_found": len(follow_ups),
        "total_processed": total_processed,
        "total_sent": total_sent,
        "total_failed": total_failed,
    }