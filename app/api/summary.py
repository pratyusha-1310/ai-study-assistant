from fastapi import APIRouter, HTTPException, status
from app.models.schemas import SummaryRequest, SummaryResponse
from app.services.rag_service import RAGService

router = APIRouter(prefix="/summary", tags=["Summary"])

@router.post("", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    """
    Generate structured study notes and highlight key concepts from uploaded materials.
    Supports an optional focus area focus.
    """
    try:
        rag_service = RAGService()
        response = rag_service.generate_summary(request.focus_area)
        return response
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during summary generation: {str(e)}"
        )
