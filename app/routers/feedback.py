from fastapi import APIRouter, Request, Depends

from app.schemas import FeedbackRequest, FeedbackResponse
from app.services.feedback_service import FeedbackService
from app.limiter import limiter

router = APIRouter(prefix="/api/v1", tags=["feedback"])


def get_feedback_service() -> FeedbackService:
    return FeedbackService()


@router.post("/feedback", response_model=FeedbackResponse)
@limiter.limit("5/minute")
async def submit_feedback(
    request: Request,
    payload: FeedbackRequest,
    service: FeedbackService = Depends(get_feedback_service),
):
    return service.submit_feedback(payload)