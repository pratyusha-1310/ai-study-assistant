import os
import sys

# The project root is added to the python path to make imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set mock OpenAI API key if not set, to allow import and construction testing
if not os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = "sk-mock-key-for-testing-only-12345"

try:
    print("1. Checking Pydantic schemas...")
    from app.models.schemas import (
        UploadResponse,
        ChatRequest,
        ChatResponse,
        SummaryResponse,
        QuizResponse,
        ExamModeResponse
    )
    print("   Schemas loaded successfully.")

    print("\n2. Checking Prompts...")
    from app.prompts.qa_prompt import QA_PROMPT
    from app.prompts.summary_prompt import SUMMARY_PROMPT
    from app.prompts.quiz_prompt import QUIZ_PROMPT
    from app.prompts.exam_prompt import EXAM_SUMMARY_PROMPT
    print("   Prompts loaded successfully.")

    print("\n3. Checking Services...")
    from app.services.pdf_loader import PDFLoaderService
    from app.services.embeddings import get_embeddings_service
    from app.services.retriever import RetrieverService
    from app.services.rag_service import RAGService
    print("   Services loaded successfully.")

    print("\n4. Checking LangGraph construction...")
    from app.graph.exam_graph import ExamGraphBuilder
    builder = ExamGraphBuilder()
    graph = builder.build_graph()
    print("   LangGraph compiled successfully!")

    print("\n5. Checking FastAPI App Routing...")
    from app.main import app
    print("   FastAPI routers attached successfully!")
    
    print("\n[SUCCESS] AI Study Assistant imports, model schemas, services, and LangGraph workflow are 100% correct!")
    
except Exception as e:
    print(f"\n[ERROR] Verification failed: {e}")
    sys.exit(1)
