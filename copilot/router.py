from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from auth.dependencies import get_current_user
from auth.models import User
from copilot.schemas import CopilotAskRequest, CopilotAskResponse
from copilot.service import ask_copilot
from database import get_db

router = APIRouter(prefix="/copilot", tags=["Copilot"])


@router.post("/ask", response_model=CopilotAskResponse)
def ask_academy_copilot(
    payload: CopilotAskRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        answer, tools_called = ask_copilot(question=payload.question, db=db)
        return CopilotAskResponse(answer=answer, tools_called=tools_called)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc