
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.models import User
from copilot.schemas import CopilotAskRequest, CopilotAskResponse
from copilot.service import ask_copilot
from database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/copilot",
    tags=["Copilot"]
)


@router.post(
    "/ask",
    response_model=CopilotAskResponse,
    status_code=status.HTTP_200_OK
)
def ask_academy_copilot(
    payload: CopilotAskRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        answer, tools_called = ask_copilot(
            question=payload.question,
            db=db,
            current_user=current_user
        )

        return CopilotAskResponse(
            answer=answer,
            tools_called=tools_called
        )

    except RuntimeError as exc:
        logger.exception("Copilot execution failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Copilot service temporarily unavailable"
        ) from exc
