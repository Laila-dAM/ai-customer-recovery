
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.dependencies import get_db
from app.models import Automation, Message
from app.services.message_context import build_message_context
from main import app


@pytest.fixture
def test_environment():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    testing_session_local = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = testing_session_local()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client, testing_session_local
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


def create_authenticated_user(client):
    response = client.post(
        "/auth/register",
        json={
            "company_name": "Context Test Company",
            "company_email": "context-company@example.com",
            "name": "Context User",
            "email": "context-user@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": "context-user@example.com",
            "password": "StrongPass123",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def create_test_resources(client, headers):
    automation_response = client.post(
        "/automations",
        headers=headers,
        json={
            "name": "Context Automation",
            "trigger": "LEAD_SEM_RESPOSTA",
            "wait_time": 24,
            "max_attempts": 3,
            "objective": "Retomar contato sobre o produto",
            "tone": "CONSULTIVO",
        },
    )

    assert automation_response.status_code == 201

    automation_id = automation_response.json()["id"]

    activation_response = client.patch(
        f"/automations/{automation_id}",
        headers=headers,
        json={"status": "ACTIVE"},
    )

    assert activation_response.status_code == 200

    lead_response = client.post(
        "/leads",
        headers=headers,
        json={"name": "Maria Silva"},
    )

    assert lead_response.status_code == 201

    lead_id = lead_response.json()["id"]

    conversation_response = client.post(
        "/conversations",
        headers=headers,
        json={
            "lead_id": lead_id,
            "channel": "whatsapp",
        },
    )

    assert conversation_response.status_code == 201

    conversation_id = conversation_response.json()["id"]

    follow_up_response = client.post(
        "/follow-ups",
        headers=headers,
        json={
            "automation_id": automation_id,
            "lead_id": lead_id,
            "conversation_id": conversation_id,
            "attempt": 2,
            "scheduled_at": "2026-12-18T12:00:00Z",
        },
    )

    assert follow_up_response.status_code == 201

    follow_up_id = follow_up_response.json()["id"]

    return (
        automation_id,
        lead_id,
        conversation_id,
        follow_up_id,
    )


def test_build_message_context(test_environment):
    client, session_local = test_environment
    headers = create_authenticated_user(client)

    (
        automation_id,
        lead_id,
        conversation_id,
        follow_up_id,
    ) = create_test_resources(client, headers)

    with session_local() as db:
        context = build_message_context(db, follow_up_id)

    assert context["customer"]["name"] == "Maria Silva"
    assert context["customer"]["status"] == "new"

    assert context["conversation"]["id"] == conversation_id
    assert context["conversation"]["channel"] == "whatsapp"
    assert context["conversation"]["messages"] == []
    assert context["conversation"]["last_interaction"] is None

    assert context["automation"]["name"] == "Context Automation"
    assert context["automation"]["objective"] == (
        "Retomar contato sobre o produto"
    )
    assert context["automation"]["tone"] == "CONSULTIVO"
    assert context["automation"]["max_attempts"] == 3

    assert context["follow_up"]["id"] == follow_up_id
    assert context["follow_up"]["attempt"] == 2
    assert context["follow_up"]["status"] == "PENDING"


def test_build_message_context_includes_message_history(
    test_environment,
):
    client, session_local = test_environment
    headers = create_authenticated_user(client)

    (
        automation_id,
        lead_id,
        conversation_id,
        follow_up_id,
    ) = create_test_resources(client, headers)

    with session_local() as db:
        first_message = Message(
            conversation_id=conversation_id,
            sender="customer",
            direction="inbound",
            content="Tenho interesse no produto.",
            created_at=datetime(
                2026, 12, 15, 10, 0, tzinfo=timezone.utc
            ),
        )

        second_message = Message(
            conversation_id=conversation_id,
            sender="attendant",
            direction="outbound",
            content="Posso ajudar com mais informações.",
            created_at=datetime(
                2026, 12, 15, 10, 5, tzinfo=timezone.utc
            ),
        )

        db.add_all([first_message, second_message])
        db.commit()

        context = build_message_context(db, follow_up_id)

    messages = context["conversation"]["messages"]

    assert len(messages) == 2
    assert messages[0]["content"] == "Tenho interesse no produto."
    assert messages[0]["direction"] == "inbound"
    assert messages[1]["content"] == (
        "Posso ajudar com mais informações."
    )
    assert messages[1]["direction"] == "outbound"
    assert context["conversation"]["last_interaction"] is not None


def test_build_message_context_rejects_missing_follow_up(
    test_environment,
):
    client, session_local = test_environment
    create_authenticated_user(client)

    with session_local() as db:
        with pytest.raises(ValueError, match="Follow-up not found"):
            build_message_context(db, 99999)


def test_build_message_context_rejects_automation_from_another_company(
    test_environment,
):
    client, session_local = test_environment
    headers = create_authenticated_user(client)

    (
        automation_id,
        lead_id,
        conversation_id,
        follow_up_id,
    ) = create_test_resources(client, headers)

    with session_local() as db:
        second_company_response = client.post(
            "/auth/register",
            json={
                "company_name": "Another Company",
                "company_email": "another-company@example.com",
                "name": "Another User",
                "email": "another-user@example.com",
                "password": "StrongPass123",
            },
        )

        assert second_company_response.status_code == 201

        automation = db.get(Automation, automation_id)
        automation.company_id = 2
        db.commit()

        with pytest.raises(
            ValueError,
            match="Automation and lead belong to different companies",
        ):
            build_message_context(db, follow_up_id)
