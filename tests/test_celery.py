from unittest.mock import patch
from tasks import send_welcome_email
import uuid
from fastapi import status

@patch("tasks.time.sleep")
def test_send_welcome_email(mock_sleep):
    result = send_welcome_email.run(
        email="test@example.com",
        username="landy",
    )

    assert result == {"status": "success", "email": "test@example.com"}
    mock_sleep.assert_called_once_with(5)

async def test_register_triggers_celery(client, mock_celery_task):
    username = f"celery_user_{uuid.uuid4().hex[:8]}"

    response = await client.post(
        "/auth/register",
        json={"username": username, "password": "secret"},
    )

    assert response.status_code == status.HTTP_200_OK
    mock_celery_task.assert_called_once()

    kwargs = mock_celery_task.call_args.kwargs
    assert kwargs["username"] == username
    assert kwargs["email"] == f"{username}@example.com"

async def test_register_duplicate_does_not_trigger_celery(client, mock_celery_task):
    username = f"dup_user_{uuid.uuid4().hex[:8]}"
    payload = {"username": username, "password": "secret"}

    first = await client.post("/auth/register", json=payload)
    assert first.status_code == status.HTTP_200_OK

    mock_celery_task.reset_mock()

    second = await client.post("/auth/register", json=payload)
    assert second.status_code == status.HTTP_400_BAD_REQUEST
    mock_celery_task.assert_not_called()

from celery_app import celery_app

def test_celery_config():
    assert celery_app.conf.task_serializer == "json"
    assert celery_app.conf.accept_content == ["json"]
    assert "send_welcome_email" in celery_app.tasks

async def test_register_celery_args_do_not_contain_password(client, mock_celery_task):
    username = f"safe_user_{uuid.uuid4().hex[:8]}"
    await client.post(
        "/auth/register",
        json={"username": username, "password": "super_secret"},
    )

    kwargs = mock_celery_task.call_args.kwargs
    assert "password" not in kwargs
    assert set(kwargs.keys()) == {"email", "username"}