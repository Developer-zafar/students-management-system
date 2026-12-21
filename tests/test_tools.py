from types import SimpleNamespace
from unittest.mock import MagicMock

from copilot.service import _execute_tool
from copilot.tools import list_courses


def test_list_courses_returns_serialized_rows():
    db = MagicMock()
    fake_course = SimpleNamespace(
        id=1,
        name="Urdu",
        description="Basics",
        credits=3,
        teacher_id=1,
    )
    db.query.return_value.all.return_value = [fake_course]

    rows = list_courses(db)

    assert len(rows) == 1
    assert rows[0]["name"] == "Urdu"


def test_student_denied_get_courses_by_teacher_without_db_hit():
    db = MagicMock()

    result = _execute_tool(
        tool_name="get_courses_by_teacher",
        raw_arguments='{"teacher_id": 1}',
        db=db,
        user_role="student",
    )

    assert result["error"] == "Forbidden for current role"
    assert result["role"] == "student"
    db.query.assert_not_called()