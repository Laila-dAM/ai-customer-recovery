
import asyncio
import logging
from collections.abc import Callable
from datetime import datetime

from app.config import settings
from app.database import SessionLocal
from app.models import FollowUp
from app.services.follow_up_runner import run_follow_up_processor


logger = logging.getLogger(__name__)


def process_follow_ups(
    send_callback: Callable[[FollowUp], bool],
    reference_time: datetime | None = None,
) -> dict:
    """
    Execute the follow-up processor using an independent database session.
    """

    db = SessionLocal()

    try:
        return run_follow_up_processor(
            db=db,
            reference_time=reference_time,
            send_callback=send_callback,
        )
    finally:
        db.close()


async def run_follow_up_background(
    send_callback: Callable[[FollowUp], bool],
) -> None:
    """
    Run the follow-up processor periodically in the background.
    """

    logger.info("Follow-up background processor started.")

    while True:
        try:
            result = await asyncio.to_thread(
                process_follow_ups,
                send_callback,
            )

            logger.info(
                "Follow-up processing completed: %s",
                result,
            )

        except asyncio.CancelledError:
            logger.info("Follow-up background processor stopped.")
            raise

        except Exception:
            logger.exception(
                "Unexpected error during follow-up background processing."
            )

        await asyncio.sleep(
            settings.follow_up_interval_seconds
        )
