from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

# Upload Endpoint Schemas
class UploadResponse(BaseModel):
    message: str
    filename: str
    chunk_count: int
    status: str

# Chat/Q&A Endpoint Schemas
class ChatRequest(BaseModel):
    question: str = Field(..., description="The user's question about the study materials.")

class SourceDocument(BaseModel):
    page_content: str
    metadata: Dict[str, Any]

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceDocument] = Field(default_factory=list)

# Summarization Endpoint Schemas
class SummaryRequest(BaseModel):
    focus_area: Optional[str] = Field(None, description="Optional focus area or topic for the summary.")

class SummaryResponse(BaseModel):
    summary: str = Field(..., description="A concise summary of the study materials.")
    key_concepts: List[str] = Field(..., description="List of key concepts highlighted in the materials.")

# Quiz Generation Endpoint Schemas
class MCQOption(BaseModel):
    key: str = Field(..., description="Option letter, e.g., 'A', 'B', 'C', 'D'")
    text: str = Field(..., description="Option text description")

class MCQQuestion(BaseModel):
    id: int = Field(..., description="Question number")
    question_text: str = Field(..., description="The multiple choice question text")
    options: List[MCQOption] = Field(..., description="List of 4 options")
    correct_option: str = Field(..., description="The key of the correct option (e.g., 'A')")
    explanation: str = Field(..., description="Explanation why the option is correct")

class QuizResponse(BaseModel):
    quiz: List[MCQQuestion] = Field(..., description="List of generated multiple-choice questions")

# Exam Mode Endpoint Schemas
class ShortAnswerQuestion(BaseModel):
    id: int
    question: str
    suggested_answer_outline: str

class ExamModeResponse(BaseModel):
    chapter_summary: str = Field(..., description="Concise overall chapter summary")
    important_topics: List[str] = Field(..., description="List of key topics extracted from the documents")
    quiz: List[MCQQuestion] = Field(..., description="10 Multiple Choice Questions")
    short_questions: List[ShortAnswerQuestion] = Field(..., description="5 Short-answer questions")
    revision_checklist: List[str] = Field(..., description="A checklist of items to revise")
    study_guide_markdown: str = Field(..., description="Complete compiled study guide in markdown format")
