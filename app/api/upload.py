import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.models.schemas import UploadResponse
from app.services.pdf_loader import PDFLoaderService
from app.services.retriever import RetrieverService

router = APIRouter(prefix="/upload", tags=["Upload"])

@router.post("", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a study PDF document.
    Extracts text, splits it into chunks, generates embeddings, and saves to vectorstore.
    """
   
    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format. Only PDF files are supported."
        )
        
    uploads_dir = os.getenv("UPLOADS_DIR", "./uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    
    file_path = os.path.join(uploads_dir, file.filename)
    
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to write uploaded file to disk: {str(e)}"
        )
        
   
    try:
        chunks = PDFLoaderService.load_and_split(file_path)
        
        retriever = RetrieverService()
        chunk_count = retriever.save_documents(chunks)
        
        return UploadResponse(
            message="Document uploaded and processed successfully.",
            filename=file.filename,
            chunk_count=chunk_count,
            status="SUCCESS"
        )
    except ValueError as val_err:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(val_err)
        )
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Processing failed: {str(e)}"
        )
