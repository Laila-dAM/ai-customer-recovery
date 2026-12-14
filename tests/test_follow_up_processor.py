
from datetime import datetime, timedelta, timezone

import pytest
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
from app.services.follow_up_processor import (
    can_process_follow_up,
    claim_follow_up,
    customer_has_replied,
    get_processable_follow_ups,
    mark_follow_up_as_failed,
    mark_follow_up_as_sent,
)


@pytest.fixture
def db_session():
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


# --------------------------------------------------
# CUSTOMER REPLY
# --------------------------------------------------


def test_customer_has_replied_returns_false_without_inbound_message(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    assert customer_has_replied(db_session, follow_up) is False


def test_customer_has_replied_returns_true_for_new_inbound_message(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    message = Message(
        conversation_id=follow_up.conversation_id,
        sender="cliente",
        direction="inbound",
        content="Tenho interesse.",
        created_at=follow_up.created_at + timedelta(minutes=1),
    )
    db_session.add(message)
    db_session.commit()

    assert customer_has_replied(db_session, follow_up) is True


def test_customer_has_replied_ignores_old_inbound_message(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    message = Message(
        conversation_id=follow_up.conversation_id,
        sender="cliente",
        direction="inbound",
        content="Mensagem antiga.",
        created_at=follow_up.created_at - timedelta(minutes=1),
    )
    db_session.add(message)
    db_session.commit()

    assert customer_has_replied(db_session, follow_up) is False


# --------------------------------------------------
# PROCESSING ELIGIBILITY
# --------------------------------------------------


def test_can_process_follow_up_returns_true_when_eligible(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    assert can_process_follow_up(db_session, follow_up) is True


def test_can_process_follow_up_rejects_inactive_automation(
    db_session,
    follow_up_data,
):
    automation = follow_up_data["automation"]
    follow_up = follow_up_data["follow_up"]

    automation.status = "PAUSED"
    db_session.commit()

    assert can_process_follow_up(db_session, follow_up) is False


def test_can_process_follow_up_rejects_closed_conversation(
    db_session,
    follow_up_data,
):
    conversation = follow_up_data["conversation"]
    follow_up = follow_up_data["follow_up"]

    conversation.status = "closed"
    db_session.commit()

    assert can_process_follow_up(db_session, follow_up) is False


def test_can_process_follow_up_rejects_customer_reply(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    message = Message(
        conversation_id=follow_up.conversation_id,
        sender="cliente",
        direction="inbound",
        content="Recebi a mensagem.",
        created_at=follow_up.created_at + timedelta(minutes=1),
    )
    db_session.add(message)
    db_session.commit()

    assert can_process_follow_up(db_session, follow_up) is False


# --------------------------------------------------
# PROCESSABLE FOLLOW-UPS
# --------------------------------------------------


def test_get_processable_follow_ups_returns_eligible_follow_up(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    result = get_processable_follow_ups(
        db_session,
        reference_time=reference_time,
    )

    assert len(result) == 1
    assert result[0].id == follow_up.id


def test_get_processable_follow_ups_ignores_customer_reply(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    message = Message(
        conversation_id=follow_up.conversation_id,
        sender="cliente",
        direction="inbound",
        content="Já respondi.",
        created_at=follow_up.created_at + timedelta(minutes=1),
    )
    db_session.add(message)
    db_session.commit()

    result = get_processable_follow_ups(
        db_session,
        reference_time=reference_time,
    )

    assert result == []


def test_get_processable_follow_ups_does_not_change_status(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    get_processable_follow_ups(
        db_session,
        reference_time=reference_time,
    )

    db_session.refresh(follow_up)

    assert follow_up.status == "PENDING"


# --------------------------------------------------
# CLAIM FOLLOW-UP
# --------------------------------------------------


def test_claim_follow_up_changes_status_to_sending(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    result = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert result is not None
    assert result.id == follow_up.id
    assert result.status == "SENDING"


def test_claim_follow_up_cannot_claim_same_follow_up_twice(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    first_result = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    second_result = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert first_result is not None
    assert first_result.status == "SENDING"
    assert second_result is None


def test_claim_follow_up_rejects_future_scheduled_follow_up(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    follow_up.scheduled_at = reference_time + timedelta(hours=1)
    db_session.commit()

    result = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert result is None

    db_session.refresh(follow_up)
    assert follow_up.status == "PENDING"


def test_claim_follow_up_rejects_inactive_automation(
    db_session,
    follow_up_data,
):
    automation = follow_up_data["automation"]
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    automation.status = "PAUSED"
    db_session.commit()

    result = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert result is None


def test_claim_follow_up_rejects_closed_conversation(
    db_session,
    follow_up_data,
):
    conversation = follow_up_data["conversation"]
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    conversation.status = "closed"
    db_session.commit()

    result = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert result is None


def test_claim_follow_up_rejects_customer_reply(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    message = Message(
        conversation_id=follow_up.conversation_id,
        sender="cliente",
        direction="inbound",
        content="Já respondi à mensagem.",
        created_at=follow_up.created_at + timedelta(minutes=1),
    )
    db_session.add(message)
    db_session.commit()

    result = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert result is None


def test_claim_follow_up_does_not_mark_follow_up_as_sent(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    result = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert result is not None
    assert result.status == "SENDING"
    assert result.sent_at is None


def test_claim_follow_up_returns_none_for_nonexistent_id(
    db_session,
    follow_up_data,
):
    reference_time = follow_up_data["now"]

    result = claim_follow_up(
        db_session,
        follow_up_id=9999,
        reference_time=reference_time,
    )

    assert result is None


# --------------------------------------------------
# MARK FOLLOW-UP AS SENT
# --------------------------------------------------


def test_mark_follow_up_as_sent_changes_status_and_records_time(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    claimed = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert claimed is not None

    sent_at = reference_time + timedelta(minutes=2)

    result = mark_follow_up_as_sent(
        db_session,
        follow_up_id=follow_up.id,
        sent_at=sent_at,
    )

    assert result.status == "SENT"
    assert result.sent_at == sent_at


def test_mark_follow_up_as_sent_uses_current_time_when_not_provided(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    result = mark_follow_up_as_sent(
        db_session,
        follow_up_id=follow_up.id,
    )

    assert result.status == "SENT"
    assert result.sent_at is not None
    assert result.sent_at.tzinfo is not None


def test_mark_follow_up_as_sent_rejects_follow_up_not_in_sending(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    with pytest.raises(ValueError):
        mark_follow_up_as_sent(
            db_session,
            follow_up_id=follow_up.id,
        )

    db_session.refresh(follow_up)

    assert follow_up.status == "PENDING"
    assert follow_up.sent_at is None


def test_mark_follow_up_as_sent_rejects_nonexistent_id(
    db_session,
    follow_up_data,
):
    with pytest.raises(ValueError):
        mark_follow_up_as_sent(
            db_session,
            follow_up_id=9999,
        )


# --------------------------------------------------
# MARK FOLLOW-UP AS FAILED
# --------------------------------------------------


def test_mark_follow_up_as_failed_changes_status(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]
    reference_time = follow_up_data["now"]

    claimed = claim_follow_up(
        db_session,
        follow_up_id=follow_up.id,
        reference_time=reference_time,
    )

    assert claimed is not None

    result = mark_follow_up_as_failed(
        db_session,
        follow_up_id=follow_up.id,
    )

    assert result.status == "FAILED"
    assert result.sent_at is None


def test_mark_follow_up_as_failed_rejects_follow_up_not_in_sending(
    db_session,
    follow_up_data,
):
    follow_up = follow_up_data["follow_up"]

    with pytest.raises(ValueError):
        mark_follow_up_as_failed(
            db_session,
            follow_up_id=follow_up.id,
        )

    db_session.refresh(follow_up)

    assert follow_up.status == "PENDING"
    assert follow_up.sent_at is None


def test_mark_follow_up_as_failed_rejects_nonexistent_id(
    db_session,
    follow_up_data,
):
    with pytest.raises(ValueError):
        mark_follow_up_as_failed(
            db_session,
            follow_up_id=9999,
        )
