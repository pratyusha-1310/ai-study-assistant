from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from app.models.schemas import ExamModeResponse
from app.services.retriever import RetrieverService
from app.graph.exam_graph import ExamGraphBuilder

router = APIRouter(prefix="/exam-mode", tags=["Exam Mode"])

class ExamModeRequest(BaseModel):
    focus_area: Optional[str] = None

@router.post("", response_model=ExamModeResponse)
async def run_exam_mode(request: ExamModeRequest):
    """
    Run the LangGraph workflow to generate a complete exam prep package.
    Generates a chapter summary, important topics, 10 MCQs, 5 short questions,
    and a revision checklist, compiled into a study guide.
    """
    try:
        retriever = RetrieverService()
        all_docs = retriever.get_all_documents()
        if not all_docs:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No study materials have been uploaded yet. Please upload a PDF document first."
            )
            
        docs_to_use = all_docs[:20]
        context = "\n\n".join([doc.page_content for doc in docs_to_use])
        
        builder = ExamGraphBuilder()
        graph = builder.build_graph()
        
        initial_state = {
            "context": context,
            "focus_area": request.focus_area,
            "intent": "generate_full_guide",
            "chapter_summary": "",
            "important_topics": [],
            "quiz": [],
            "short_questions": [],
            "revision_checklist": [],
            "study_guide_markdown": ""
        }
        
        final_state = graph.invoke(initial_state)
        
        return ExamModeResponse(
            chapter_summary=final_state.get("chapter_summary", ""),
            important_topics=final_state.get("important_topics", []),
            quiz=final_state.get("quiz", []),
            short_questions=final_state.get("short_questions", []),
            revision_checklist=final_state.get("revision_checklist", []),
            study_guide_markdown=final_state.get("study_guide_markdown", "")
        )
    except HTTPException as he:
        raise he
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"LangGraph execution failed: {str(e)}"
        )
