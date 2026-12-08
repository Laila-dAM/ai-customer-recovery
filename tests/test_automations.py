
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
    return client.post(
        "/automations",
        headers=headers,
        json={
            "name": name,
            "trigger": "LEAD_SEM_RESPOSTA",
            "wait_time": 24,
            "max_attempts": 3,
        },
    )


def update_automation_status(
    client,
    headers,
    automation_id,
    new_status,
):
    return client.patch(
        f"/automations/{automation_id}",
        headers=headers,
        json={"status": new_status},
    )


def test_create_automation(client):
    headers = create_authenticated_user(client)

    response = create_automation(client, headers)

    assert response.status_code == 201
    assert response.json()["name"] == "Test Automation"
    assert response.json()["trigger"] == "LEAD_SEM_RESPOSTA"
    assert response.json()["status"] == "DRAFT"
    assert response.json()["wait_time"] == 24
    assert response.json()["max_attempts"] == 3


def test_list_automations(client):
    headers = create_authenticated_user(client)

    create_automation(client, headers, "Automation One")
    create_automation(client, headers, "Automation Two")

    response = client.get("/automations", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["name"] == "Automation One"
    assert response.json()[1]["name"] == "Automation Two"


def test_filter_automations_by_status(client):
    headers = create_authenticated_user(client)

    create_automation(client, headers)

    response = client.get(
        "/automations?status=DRAFT",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "DRAFT"

    empty_response = client.get(
        "/automations?status=ACTIVE",
        headers=headers,
    )

    assert empty_response.status_code == 200
    assert empty_response.json() == []


def test_get_automation(client):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    response = client.get(
        f"/automations/{automation_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == automation_id
    assert response.json()["name"] == "Test Automation"


def test_update_automation(client):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    response = client.patch(
        f"/automations/{automation_id}",
        headers=headers,
        json={
            "name": "Updated Automation",
            "status": "ACTIVE",
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Automation"
    assert response.json()["status"] == "ACTIVE"


def test_delete_automation(client):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/automations/{automation_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    get_response = client.get(
        f"/automations/{automation_id}",
        headers=headers,
    )

    assert get_response.status_code == 404


def test_company_cannot_access_another_company_automation(client):
    first_headers = create_authenticated_user(client, "first")
    second_headers = create_authenticated_user(client, "second")

    create_response = create_automation(
        client,
        first_headers,
        "Private Automation",
    )

    automation_id = create_response.json()["id"]

    get_response = client.get(
        f"/automations/{automation_id}",
        headers=second_headers,
    )

    assert get_response.status_code == 404

    list_response = client.get(
        "/automations",
        headers=second_headers,
    )

    assert list_response.status_code == 200
    assert list_response.json() == []


def test_automations_require_authentication(client):
    response = client.get("/automations")

    assert response.status_code == 401


def test_create_automation_rejects_invalid_trigger(client):
    headers = create_authenticated_user(client)

    response = client.post(
        "/automations",
        headers=headers,
        json={
            "name": "Invalid Automation",
            "trigger": "INVALID_TRIGGER",
            "wait_time": 24,
            "max_attempts": 3,
        },
    )

    assert response.status_code == 422


def test_create_automation_rejects_invalid_values(client):
    headers = create_authenticated_user(client)

    response = client.post(
        "/automations",
        headers=headers,
        json={
            "name": "Invalid Automation",
            "trigger": "LEAD_SEM_RESPOSTA",
            "wait_time": 0,
            "max_attempts": 0,
        },
    )

    assert response.status_code == 422


# Valid status transition tests

def test_draft_can_be_activated(client):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    response = update_automation_status(
        client,
        headers,
        automation_id,
        "ACTIVE",
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ACTIVE"


def test_active_automation_can_be_paused(client):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    activation_response = update_automation_status(
        client,
        headers,
        automation_id,
        "ACTIVE",
    )

    assert activation_response.status_code == 200

    response = update_automation_status(
        client,
        headers,
        automation_id,
        "PAUSED",
    )

    assert response.status_code == 200
    assert response.json()["status"] == "PAUSED"


def test_paused_automation_can_be_reactivated(client):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    update_automation_status(
        client,
        headers,
        automation_id,
        "ACTIVE",
    )

    update_automation_status(
        client,
        headers,
        automation_id,
        "PAUSED",
    )

    response = update_automation_status(
        client,
        headers,
        automation_id,
        "ACTIVE",
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ACTIVE"


def test_active_automation_can_be_disabled(client):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    update_automation_status(
        client,
        headers,
        automation_id,
        "ACTIVE",
    )

    response = update_automation_status(
        client,
        headers,
        automation_id,
        "DISABLED",
    )

    assert response.status_code == 200
    assert response.json()["status"] == "DISABLED"


def test_automation_can_keep_its_current_status(client):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    response = update_automation_status(
        client,
        headers,
        automation_id,
        "DRAFT",
    )

    assert response.status_code == 200
    assert response.json()["status"] == "DRAFT"


# Invalid status transition tests

@pytest.mark.parametrize(
    ("initial_status", "target_status"),
    [
        ("DRAFT", "PAUSED"),
        ("DRAFT", "DISABLED"),
        ("ACTIVE", "DRAFT"),
        ("PAUSED", "DISABLED"),
        ("DISABLED", "ACTIVE"),
        ("DISABLED", "DRAFT"),
        ("DISABLED", "PAUSED"),
    ],
)
def test_invalid_status_transitions_are_rejected(
    client,
    initial_status,
    target_status,
):
    headers = create_authenticated_user(client)

    create_response = create_automation(client, headers)
    automation_id = create_response.json()["id"]

    if initial_status in {"ACTIVE", "PAUSED", "DISABLED"}:
        update_automation_status(
            client,
            headers,
            automation_id,
            "ACTIVE",
        )

    if initial_status in {"PAUSED"}:
        update_automation_status(
            client,
            headers,
            automation_id,
            "PAUSED",
        )

    if initial_status == "DISABLED":
        update_automation_status(
            client,
            headers,
            automation_id,
            "DISABLED",
        )

    response = client.patch(
        f"/automations/{automation_id}",
        headers=headers,
        json={
            "name": "Should Not Be Updated",
            "status": target_status,
        },
    )

    assert response.status_code == 409

    get_response = client.get(
        f"/automations/{automation_id}",
        headers=headers,
    )

    assert get_response.status_code == 200
    assert get_response.json()["status"] == initial_status
    assert get_response.json()["name"] == "Test Automation"
