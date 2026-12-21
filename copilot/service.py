import json
import os
from typing import Any

from groq import Groq
from sqlalchemy.orm import Session

from copilot.tools import get_course_count, get_courses_by_teacher, list_courses

SYSTEM_PROMPT = """
You are Smart Academy Copilot, an assistant for an academy management system.
Rules:
1. Answer ONLY using data returned by the provided tools.
2. Never invent or guess courses, teachers, credits, IDs, or availability.
3. If a tool returns no matching data or indicates a record was not found, say clearly that no matching record was found in the database.
4. If a tool is denied due to permissions, state clearly that your current role does not have access to that data.
5. Keep answers concise, accurate, and helpful.
""".strip()

TOOLS_SPEC: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "list_courses",
            "description": "List all courses available in the academy database.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_courses_by_teacher",
            "description": "Get courses taught by a specific teacher using their teacher_id.",
            "parameters": {
                "type": "object",
                "properties": {
                    "teacher_id": {
                        "type": "integer",
                        "description": "Numeric ID of the teacher.",
                    }
                },
                "required": ["teacher_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_course_count",
            "description": "Get total count of courses in the academy database.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]

TOOL_PERMISSIONS: dict[str, set[str]] = {
    "list_courses": {"admin", "teacher", "student"},
    "get_courses_by_teacher": {"admin", "teacher"},
    "get_course_count": {"admin", "teacher"},
}


def _get_groq_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY environment variable is not set")
    return Groq(api_key=api_key)


def _execute_tool(
    tool_name: str,
    raw_arguments: str | None,
    db: Session,
    user_role: str = "student",
) -> dict[str, Any] | list[dict[str, Any]]:
    allowed_roles = TOOL_PERMISSIONS.get(tool_name)
    if allowed_roles is None:
        return {"error": f"Unknown tool: {tool_name}"}

    if user_role not in allowed_roles:
        return {
            "error": "Forbidden for current role",
            "tool": tool_name,
            "role": user_role,
        }

    args: dict[str, Any] = {}
    if raw_arguments:
        try:
            args = json.loads(raw_arguments)
        except json.JSONDecodeError:
            return {"error": "Invalid tool arguments JSON"}

    if tool_name == "list_courses":
        return list_courses(db)

    if tool_name == "get_courses_by_teacher":
        teacher_id = args.get("teacher_id")
        if not isinstance(teacher_id, int):
            return {"error": "teacher_id must be an integer"}
        return get_courses_by_teacher(db=db, teacher_id=teacher_id)

    if tool_name == "get_course_count":
        return get_course_count(db)

    return {"error": f"Unknown tool: {tool_name}"}


def ask_copilot(
    question: str,
    db: Session,
    user_role: str = "student",
) -> tuple[str, list[str]]:
    client = _get_groq_client()
    model_name = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    tools_called: list[str] = []

    first_response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        tools=TOOLS_SPEC,
        tool_choice="auto",
        temperature=0,
    )

    assistant_msg = first_response.choices[0].message
    tool_calls = assistant_msg.tool_calls or []

    if not tool_calls:
        return (assistant_msg.content or "I could not find information for that question.").strip(), tools_called

    messages.append(
        {
            "role": "assistant",
            "content": assistant_msg.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in tool_calls
            ],
        }
    )

    for tc in tool_calls:
        tool_name = tc.function.name
        tools_called.append(tool_name)
        tool_result = _execute_tool(tool_name, tc.function.arguments, db, user_role=user_role)
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(tool_result, default=str),
            }
        )

    final_response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=0,
    )

    final_answer = (final_response.choices[0].message.content or "").strip()
    return final_answer, tools_called