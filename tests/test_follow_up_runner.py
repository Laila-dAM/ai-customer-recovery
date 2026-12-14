
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import (
    Automation,
    Company,
    Conversation,
    FollowUp,
    Lead,
    Message,
)
from app.services.follow_up_runner import run_follow_up_processor


def db_session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    testing_session = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)
    db = testing_session()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


import pytest


@pytest.fixture
def db_session():
    yield from db_session_fixture()


@pytest.fixture
def follow_up_data(db_session):
    now = datetime.now(timezone.utc)

    company = Company(
        name="Empresa de Teste",
        email="teste@empresa.com",
    )
    db_session.add(company)
    db_session.flush()

    lead = Lead(
        company_id=company.id,
        name="Cliente de Teste",
        email="cliente@teste.com",
    )
    db_session.add(lead)
    db_session.flush()

    conversation = Conversation(
        company_id=company.id,
        lead_id=lead.id,
        channel="whatsapp",
        status="open",
    )
    db_session.add(conversation)
    db_session.flush()

    automation = Automation(
        company_id=company.id,
        name="Automação de Teste",
        trigger="LEAD_SEM_RESPOSTA",
        status="ACTIVE",
        wait_time=24,
        max_attempts=3,
    )
    db_session.add(automation)
    db_session.flush()

    follow_up = FollowUp(
        automation_id=automation.id,
        lead_id=lead.id,
        conversation_id=conversation.id,
        attempt=1,
        scheduled_at=now - timedelta(minutes=5),
        status="PENDING",
    )
    db_session.add(follow_up)
    db_session.commit()
    db_session.refresh(follow_up)

    return {
        "company": company,
        "lead": lead,
        "conversation": conversation,
        "automation": automation,
        "follow_up": follow_up,
        "now": now,
    }


def test_run_follow_up_processor_finds_due_follow_up(
    db_session,
    follow_up_data,
):
    result = run_follow_up_processor(
        db_session,
        reference_time=follow_up_data["now"],
    )

    assert result["total_found"] == 1


def test_run_follow_up_processor_claims_follow_up(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    result = run_follow_up_processor(
        db_session,
        reference_time=follow_up_data["now"],
    )

    db_session.refresh(follow_up)

    assert result["total_processed"] == 1
    assert follow_up.status == "SENDING"


def test_run_follow_up_processor_does_not_mark_follow_up_as_sent(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    result = run_follow_up_processor(
        db_session,
        reference_time=follow_up_data["now"],
    )

    db_session.refresh(follow_up)

    assert result["total_sent"] == 0
    assert follow_up.status == "SENDING"
    assert follow_up.sent_at is None


def test_run_follow_up_processor_returns_expected_counters(
    db_session,
    follow_up_data,
):
    result = run_follow_up_processor(
        db_session,
        reference_time=follow_up_data["now"],
    )

    assert result == {
        "total_found": 1,
        "total_processed": 1,
        "total_sent": 0,
        "total_failed": 0,
    }


def test_run_follow_up_processor_ignores_future_follow_up(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    now = follow_up_data["now"]

    follow_up.scheduled_at = now + timedelta(hours=1)
    db_session.commit()

    result = run_follow_up_processor(
        db_session,
        reference_time=now,
    )

    db_session.refresh(follow_up)

    assert result["total_found"] == 0
    assert result["total_processed"] == 0
    assert follow_up.status == "PENDING"


def test_run_follow_up_processor_ignores_inactive_automation(
    db_session,
    follow_up_data,
):
    automation = follow_up_data["automation"]
    follow_up = follow_up_data["follow_up"]

    automation.status = "PAUSED"
    db_session.commit()

    result = run_follow_up_processor(
        db_session,
        reference_time=follow_up_data["now"],
    )

    db_session.refresh(follow_up)

    assert result["total_found"] == 0
    assert follow_up.status == "PENDING"


def test_run_follow_up_processor_ignores_closed_conversation(
    db_session,
    follow_up_data,
):
    conversation = follow_up_data["conversation"]
    follow_up = follow_up_data["follow_up"]

    conversation.status = "closed"
    db_session.commit()

    result = run_follow_up_processor(
        db_session,
        reference_time=follow_up_data["now"],
    )

    db_session.refresh(follow_up)

    assert result["total_found"] == 0
    assert follow_up.status == "PENDING"


def test_run_follow_up_processor_does_not_process_customer_reply(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    message = Message(
        conversation_id=follow_up.conversation_id,
        sender="cliente",
        direction="inbound",
        content="Já respondi.",
        created_at=follow_up.created_at + timedelta(minutes=1),
    )
    db_session.add(message)
    db_session.commit()

    result = run_follow_up_processor(
        db_session,
        reference_time=follow_up_data["now"],
    )

    db_session.refresh(follow_up)

    assert result["total_found"] == 0
    assert result["total_processed"] == 0
    assert follow_up.status == "PENDING"


def test_run_follow_up_processor_does_not_claim_same_follow_up_twice(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    now = follow_up_data["now"]

    first_result = run_follow_up_processor(
        db_session,
        reference_time=now,
    )

    second_result = run_follow_up_processor(
        db_session,
        reference_time=now,
    )

    db_session.refresh(follow_up)

    assert first_result["total_processed"] == 1
    assert second_result["total_processed"] == 0
    assert follow_up.status == "SENDING"


def test_run_follow_up_processor_returns_zero_when_no_follow_ups_exist(
    db_session,
):
    result = run_follow_up_processor(db_session)

    assert result == {
        "total_found": 0,
        "total_processed": 0,
        "total_sent": 0,
        "total_failed": 0,
    }


def test_run_follow_up_processor_marks_follow_up_as_sent(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    result = run_follow_up_processor(
        db=db_session,
        reference_time=follow_up_data["now"],
        send_callback=lambda follow_up: True,
    )

    db_session.refresh(follow_up)

    assert result["total_processed"] == 1
    assert result["total_sent"] == 1
    assert result["total_failed"] == 0
    assert follow_up.status == "SENT"
    assert follow_up.sent_at is not None


def test_run_follow_up_processor_marks_follow_up_as_failed(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    result = run_follow_up_processor(
        db=db_session,
        reference_time=follow_up_data["now"],
        send_callback=lambda follow_up: False,
    )

    db_session.refresh(follow_up)

    assert result["total_processed"] == 1
    assert result["total_sent"] == 0
    assert result["total_failed"] == 1
    assert follow_up.status == "FAILED"
    assert follow_up.sent_at is None


def test_run_follow_up_processor_handles_send_exception(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    def failing_send_callback(follow_up):
        raise RuntimeError("Falha simulada no envio")

    result = run_follow_up_processor(
        db=db_session,
        reference_time=follow_up_data["now"],
        send_callback=failing_send_callback,
    )

    db_session.refresh(follow_up)

    assert result["total_processed"] == 1
    assert result["total_sent"] == 0
    assert result["total_failed"] == 1
    assert follow_up.status == "FAILED"
