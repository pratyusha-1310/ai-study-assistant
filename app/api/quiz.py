from fastapi import APIRouter, HTTPException, status
from app.models.schemas import QuizResponse
from app.services.rag_service import RAGService

router = APIRouter(prefix="/quiz", tags=["Quiz"])

@router.post("", response_model=QuizResponse)
async def generate_quiz():
    """
    Generate exactly 10 high-quality multiple-choice questions (MCQs) with an answer key
    based strictly on uploaded documents.
    """
    try:
        rag_service = RAGService()
        response = rag_service.generate_quiz()
        return response
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during quiz generation: {str(e)}"
        )
