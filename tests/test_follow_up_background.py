
import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.services import follow_up_background


@pytest.fixture
def anyio_backend():
    return "asyncio"


def test_process_follow_ups_uses_and_closes_database_session(monkeypatch):
    mock_db = MagicMock()
    mock_result = {
        "total_found": 1,
        "total_processed": 1,
        "total_sent": 1,
        "total_failed": 0,
    }

    mock_runner = MagicMock(return_value=mock_result)

    monkeypatch.setattr(
        follow_up_background,
        "SessionLocal",
        MagicMock(return_value=mock_db),
    )
    monkeypatch.setattr(
        follow_up_background,
        "run_follow_up_processor",
        mock_runner,
    )

    send_callback = MagicMock(return_value=True)

    result = follow_up_background.process_follow_ups(
        send_callback=send_callback,
    )

    assert result == mock_result
    mock_runner.assert_called_once()
    mock_db.close.assert_called_once()


def test_process_follow_ups_closes_session_when_processing_fails(monkeypatch):
    mock_db = MagicMock()

    mock_runner = MagicMock(
        side_effect=RuntimeError("Processing error")
    )

    monkeypatch.setattr(
        follow_up_background,
        "SessionLocal",
        MagicMock(return_value=mock_db),
    )
    monkeypatch.setattr(
        follow_up_background,
        "run_follow_up_processor",
        mock_runner,
    )

    with pytest.raises(RuntimeError, match="Processing error"):
        follow_up_background.process_follow_ups(
            send_callback=MagicMock(return_value=True),
        )

    mock_db.close.assert_called_once()


@pytest.mark.anyio
async def test_background_processor_runs_periodically(monkeypatch):
    mock_result = {
        "total_found": 1,
        "total_processed": 1,
        "total_sent": 1,
        "total_failed": 0,
    }

    mock_to_thread = AsyncMock(return_value=mock_result)
    mock_sleep = AsyncMock(
        side_effect=asyncio.CancelledError
    )

    monkeypatch.setattr(
        follow_up_background.asyncio,
        "to_thread",
        mock_to_thread,
    )
    monkeypatch.setattr(
        follow_up_background.asyncio,
        "sleep",
        mock_sleep,
    )

    with pytest.raises(asyncio.CancelledError):
        await follow_up_background.run_follow_up_background(
            send_callback=MagicMock(return_value=True),
        )

    mock_to_thread.assert_awaited_once()
    mock_sleep.assert_awaited_once_with(
        follow_up_background.settings.follow_up_interval_seconds
    )


@pytest.mark.anyio
async def test_background_processor_continues_after_processing_error(
    monkeypatch,
):
    mock_result = {
        "total_found": 0,
        "total_processed": 0,
        "total_sent": 0,
        "total_failed": 0,
    }

    mock_to_thread = AsyncMock(
        side_effect=[
            RuntimeError("Temporary processing error"),
            mock_result,
        ]
    )

    mock_sleep = AsyncMock(
        side_effect=[
            None,
            asyncio.CancelledError,
        ]
    )

    monkeypatch.setattr(
        follow_up_background.asyncio,
        "to_thread",
        mock_to_thread,
    )
    monkeypatch.setattr(
        follow_up_background.asyncio,
        "sleep",
        mock_sleep,
    )

    with pytest.raises(asyncio.CancelledError):
        await follow_up_background.run_follow_up_background(
            send_callback=MagicMock(return_value=True),
        )

    assert mock_to_thread.await_count == 2
    assert mock_sleep.await_count == 2
