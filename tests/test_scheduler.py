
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
)
from app.services.scheduler import get_due_follow_ups


@pytest.fixture
def db():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


@pytest.fixture
def test_data(db):
    company = Company(
        name="Test Company",
        email="company@example.com",
    )
    db.add(company)
    db.flush()

    lead = Lead(
        company_id=company.id,
        name="Test Lead",
    )
    db.add(lead)
    db.flush()

    conversation = Conversation(
        company_id=company.id,
        lead_id=lead.id,
        channel="whatsapp",
        status="open",
    )
    db.add(conversation)
    db.flush()

    automation = Automation(
        company_id=company.id,
        name="Test Automation",
        trigger="LEAD_SEM_RESPOSTA",
        status="ACTIVE",
        wait_time=24,
        max_attempts=3,
    )
    db.add(automation)
    db.flush()

    db.commit()

    return {
        "company": company,
        "lead": lead,
        "conversation": conversation,
        "automation": automation,
    }


def create_follow_up(
    db,
    test_data,
    scheduled_at,
    status="PENDING",
):
    follow_up = FollowUp(
        automation_id=test_data["automation"].id,
        lead_id=test_data["lead"].id,
        conversation_id=test_data["conversation"].id,
        attempt=1,
        scheduled_at=scheduled_at,
        status=status,
    )

    db.add(follow_up)
    db.commit()
    db.refresh(follow_up)

    return follow_up


def test_scheduler_returns_due_follow_ups(db, test_data):
    now = datetime.now(timezone.utc)

    due_follow_up = create_follow_up(
        db,
        test_data,
        now - timedelta(hours=1),
    )

    result = get_due_follow_ups(db, now)

    assert len(result) == 1
    assert result[0].id == due_follow_up.id


def test_scheduler_ignores_future_follow_ups(db, test_data):
    now = datetime.now(timezone.utc)

    create_follow_up(
        db,
        test_data,
        now + timedelta(hours=1),
    )

    result = get_due_follow_ups(db, now)

    assert result == []


def test_scheduler_ignores_cancelled_follow_ups(db, test_data):
    now = datetime.now(timezone.utc)

    create_follow_up(
        db,
        test_data,
        now - timedelta(hours=1),
        status="CANCELLED",
    )

    result = get_due_follow_ups(db, now)

    assert result == []


def test_scheduler_ignores_inactive_automations(db, test_data):
    now = datetime.now(timezone.utc)

    test_data["automation"].status = "PAUSED"
    db.commit()

    create_follow_up(
        db,
        test_data,
        now - timedelta(hours=1),
    )

    result = get_due_follow_ups(db, now)

    assert result == []


def test_scheduler_does_not_change_follow_up_status(db, test_data):
    now = datetime.now(timezone.utc)

    follow_up = create_follow_up(
        db,
        test_data,
        now - timedelta(hours=1),
    )

    get_due_follow_ups(db, now)

    db.refresh(follow_up)

    assert follow_up.status == "PENDING"


def test_scheduler_returns_pending_and_scheduled(db, test_data):
    now = datetime.now(timezone.utc)

    pending = create_follow_up(
        db,
        test_data,
        now - timedelta(hours=2),
        status="PENDING",
    )

    scheduled = create_follow_up(
        db,
        test_data,
        now - timedelta(hours=1),
        status="SCHEDULED",
    )

    result = get_due_follow_ups(db, now)

    assert [item.id for item in result] == [
        pending.id,
        scheduled.id,
    ]


def test_scheduler_uses_utc_for_naive_reference_time(db, test_data):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    follow_up = create_follow_up(
        db,
        test_data,
        now.replace(tzinfo=timezone.utc),
    )

    result = get_due_follow_ups(db, now)

    assert len(result) == 1
    assert result[0].id == follow_up.id
