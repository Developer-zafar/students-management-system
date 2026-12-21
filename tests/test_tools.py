from types import SimpleNamespace
from unittest.mock import MagicMock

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