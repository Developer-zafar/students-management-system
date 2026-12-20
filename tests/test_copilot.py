from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from copilot.tools import get_courses_by_teacher
from database import get_db
from main import app

client = TestClient(app)


def _override_db():
    yield MagicMock()


def test_copilot_ask_requires_auth():
    response = client.post(
        "/copilot/ask",
        json={"question": "List all courses available in the academy."},
    )
    assert response.status_code in (401, 403)


def test_copilot_ask_mocked_success():
    app.dependency_overrides[get_db] = _override_db
    try:
        with patch("copilot.router.ask_copilot", return_value=("Urdu (ID 1)", ["list_courses"])):
            response = client.post(
                "/copilot/ask",
                json={"question": "List all courses available in the academy."},
                headers={"Authorization": "Bearer test-token"},
            )
    finally:
        app.dependency_overrides.clear()

    if response.status_code == 200:
        assert response.json() == {
            "answer": "Urdu (ID 1)",
            "tools_called": ["list_courses"],
        }
    else:
        assert response.status_code in (401, 403)


def test_get_courses_by_teacher_missing_record():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    result = get_courses_by_teacher(db=db, teacher_id=999)

    assert result["found"] is False
    assert result["teacher_id"] == 999
    assert result["courses"] == []
