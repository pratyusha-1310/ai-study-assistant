import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
# Resolving absolute paths for frontend assets and environment file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # app/ directory
ENV_PATH = os.path.join(os.path.dirname(BASE_DIR), ".env")
loaded = load_dotenv(dotenv_path=ENV_PATH)
print("\n" + "="*60)
print(f"   [STUDY AI DIAGNOSTIC] Searching for .env at: {ENV_PATH}")
print(f"   [STUDY AI DIAGNOSTIC] .env File Exists: {os.path.exists(ENV_PATH)}")
print(f"   [STUDY AI DIAGNOSTIC] load_dotenv() Status: {loaded}")
key = os.getenv("OPENAI_API_KEY")
if key:
    print(f"   [STUDY AI DIAGNOSTIC] OPENAI_API_KEY Loaded: {key[:10]}...{key[-5:]}")
else:
    print("   [STUDY AI DIAGNOSTIC] OPENAI_API_KEY NOT FOUND IN ENVIRONMENT!")
print("="*60 + "\n")
STATIC_DIR = os.path.join(BASE_DIR, "static")
# Importing API routers
from app.api import upload, chat, summary, quiz, exam_mode
# Initializing FastAPI app
app = FastAPI(
    title="AI Study Assistant",
    description="A production-style FastAPI server implementing document-based Q&A, summary, quiz, and exam preparation using LangChain, FAISS, and LangGraph.",
    version="1.0.0" 
)
# Configuring CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Register API routes
app.include_router(upload.router)
app.include_router(chat.router)
app.include_router(summary.router)
app.include_router(quiz.router)
app.include_router(exam_mode.router)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
@app.get("/", tags=["UI"])
async def root():
    """
    Serves the AI Study Assistant dashboard interface.
    """
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))
@app.get("/health", tags=["Health Check"])
async def health_check():
    """
    Health check endpoint to ensure server and configuration are operating.
    """
    api_key_configured = bool(os.getenv("OPENAI_API_KEY"))
    return {
        "status": "healthy",
        "environment": {
            "openai_api_key_configured": api_key_configured,
            "vectorstore_dir": os.getenv("VECTORSTORE_DIR", "./vectorstore"),
            "uploads_dir": os.getenv("UPLOADS_DIR", "./uploads")
        }
    }
if __name__ == "__main__":
    import uvicorn
    # Reading host and port from env
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    
    # Running the application
    uvicorn.run("main:app", host=host, port=port, reload=True)
 