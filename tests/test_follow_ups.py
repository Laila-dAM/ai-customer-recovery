
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.dependencies import get_db
from main import app


@pytest.fixture
def client():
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
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


def create_authenticated_user(client, suffix="first"):
    response = client.post(
        "/auth/register",
        json={
            "company_name": f"Company {suffix}",
            "company_email": f"company-{suffix}@example.com",
            "name": f"User {suffix}",
            "email": f"user-{suffix}@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": f"user-{suffix}@example.com",
            "password": "StrongPass123",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def create_automation(client, headers, name="Test Automation"):
    response = client.post(
        "/automations",
        headers=headers,
        json={
            "name": name,
            "trigger": "LEAD_SEM_RESPOSTA",
            "wait_time": 24,
            "max_attempts": 3,
        },
    )

    assert response.status_code == 201

    automation_id = response.json()["id"]

    activation_response = client.patch(
        f"/automations/{automation_id}",
        headers=headers,
        json={"status": "ACTIVE"},
    )

    assert activation_response.status_code == 200

    return automation_id


def create_lead(client, headers, name="Test Lead"):
    response = client.post(
        "/leads",
        headers=headers,
        json={"name": name},
    )

    assert response.status_code == 201

    return response.json()["id"]


def create_conversation(client, headers, lead_id):
    response = client.post(
        "/conversations",
        headers=headers,
        json={
            "lead_id": lead_id,
            "channel": "whatsapp",
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def create_follow_up(
    client,
    headers,
    automation_id,
    lead_id,
    conversation_id,
    attempt=1,
    scheduled_at="2026-12-09T12:00:00Z",
):
    return client.post(
        "/follow-ups",
        headers=headers,
        json={
            "automation_id": automation_id,
            "lead_id": lead_id,
            "conversation_id": conversation_id,
            "attempt": attempt,
            "scheduled_at": scheduled_at,
        },
    )


def create_test_resources(client, headers):
    automation_id = create_automation(client, headers)
    lead_id = create_lead(client, headers)
    conversation_id = create_conversation(
        client,
        headers,
        lead_id,
    )

    return automation_id, lead_id, conversation_id


def test_create_follow_up(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["automation_id"] == automation_id
    assert data["lead_id"] == lead_id
    assert data["conversation_id"] == conversation_id
    assert data["attempt"] == 1
    assert data["status"] == "PENDING"
    assert data["sent_at"] is None


def test_list_follow_ups(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    response = client.get(
        "/follow-ups",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "PENDING"


def test_filter_follow_ups_by_status(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    create_response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    assert create_response.status_code == 201

    follow_up_id = create_response.json()["id"]

    cancel_response = client.patch(
        f"/follow-ups/{follow_up_id}",
        headers=headers,
        json={"status": "CANCELLED"},
    )

    assert cancel_response.status_code == 200

    response = client.get(
        "/follow-ups?status=CANCELLED",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "CANCELLED"

    empty_response = client.get(
        "/follow-ups?status=SENT",
        headers=headers,
    )

    assert empty_response.status_code == 200
    assert empty_response.json() == []


def test_get_follow_up(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    create_response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    follow_up_id = create_response.json()["id"]

    response = client.get(
        f"/follow-ups/{follow_up_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == follow_up_id
    assert response.json()["status"] == "PENDING"


def test_cancel_follow_up(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    create_response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    follow_up_id = create_response.json()["id"]

    response = client.patch(
        f"/follow-ups/{follow_up_id}",
        headers=headers,
        json={"status": "CANCELLED"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_reschedule_pending_follow_up(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    create_response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    follow_up_id = create_response.json()["id"]

    new_scheduled_at = "2026-12-10T15:00:00Z"

    response = client.patch(
        f"/follow-ups/{follow_up_id}",
        headers=headers,
        json={"scheduled_at": new_scheduled_at},
    )

    assert response.status_code == 200
    assert response.json()["scheduled_at"] == new_scheduled_at


def test_follow_up_rejects_manual_sent_status(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    create_response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    follow_up_id = create_response.json()["id"]

    response = client.patch(
        f"/follow-ups/{follow_up_id}",
        headers=headers,
        json={"status": "SENT"},
    )

    assert response.status_code == 422


def test_cancelled_follow_up_cannot_be_rescheduled(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    create_response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    follow_up_id = create_response.json()["id"]

    client.patch(
        f"/follow-ups/{follow_up_id}",
        headers=headers,
        json={"status": "CANCELLED"},
    )

    response = client.patch(
        f"/follow-ups/{follow_up_id}",
        headers=headers,
        json={"scheduled_at": "2026-12-11T12:00:00Z"},
    )

    assert response.status_code == 409


def test_follow_up_requires_active_automation(client):
    headers = create_authenticated_user(client)

    automation_response = client.post(
        "/automations",
        headers=headers,
        json={
            "name": "Draft Automation",
            "trigger": "LEAD_SEM_RESPOSTA",
            "wait_time": 24,
            "max_attempts": 3,
        },
    )

    assert automation_response.status_code == 201

    automation_id = automation_response.json()["id"]
    lead_id = create_lead(client, headers)
    conversation_id = create_conversation(
        client,
        headers,
        lead_id,
    )

    response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    assert response.status_code == 409


def test_follow_up_rejects_conversation_from_another_lead(client):
    headers = create_authenticated_user(client)

    automation_id = create_automation(client, headers)

    first_lead_id = create_lead(
        client,
        headers,
        "First Lead",
    )

    second_lead_id = create_lead(
        client,
        headers,
        "Second Lead",
    )

    conversation_id = create_conversation(
        client,
        headers,
        first_lead_id,
    )

    response = create_follow_up(
        client,
        headers,
        automation_id,
        second_lead_id,
        conversation_id,
    )

    assert response.status_code == 422


def test_company_cannot_access_another_company_follow_up(client):
    first_headers = create_authenticated_user(client, "first")
    second_headers = create_authenticated_user(client, "second")

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, first_headers)
    )

    create_response = create_follow_up(
        client,
        first_headers,
        automation_id,
        lead_id,
        conversation_id,
    )

    assert create_response.status_code == 201

    follow_up_id = create_response.json()["id"]

    get_response = client.get(
        f"/follow-ups/{follow_up_id}",
        headers=second_headers,
    )

    assert get_response.status_code == 404

    list_response = client.get(
        "/follow-ups",
        headers=second_headers,
    )

    assert list_response.status_code == 200
    assert list_response.json() == []


def test_follow_ups_require_authentication(client):
    response = client.get("/follow-ups")

    assert response.status_code == 401


def test_create_follow_up_rejects_invalid_values(client):
    headers = create_authenticated_user(client)

    automation_id, lead_id, conversation_id = (
        create_test_resources(client, headers)
    )

    response = create_follow_up(
        client,
        headers,
        automation_id,
        lead_id,
        conversation_id,
        attempt=0,
    )

    assert response.status_code == 422
