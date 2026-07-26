# AI Study Assistant

A production-ready AI Study Assistant that enables students and educators to upload PDF materials and engage with them via Retrieval-Augmented Generation (RAG). The assistant supports contextual Chat (Q&A), Summarization, MCQ Quiz generation, and a complete LangGraph-powered Exam Mode.

---

## Architecture Overview

The application follows clean architecture principles, separating the API router layer, domain models, backend services, and orchestration workflows.

```mermaid
graph TD
    A[Client Uploads PDF] --> B[FastAPI Endpoint: /upload]
    B --> C[PDF Loader Service: PyPDF + Text Splitter]
    C --> D[Embeddings Service: OpenAI text-embedding-3-small]
    D --> E[Vectorstore: FAISS local db]
    
    F[Client Requests] --> G[FastAPI Endpoints: /chat, /summary, /quiz]
    G --> H[RAG Service]
    H --> E
    H --> I[OpenAI ChatCompletion: gpt-4o-mini]
    
    J[Client Request: /exam-mode] --> K[LangGraph Workflow Engine]
    K --> E
    K --> L[Intent Router Node]
    L --> M[Summary Node]
    M --> N[Topic Extraction Node]
    N --> O[Quiz Node]
    O --> P[Short Answer Node]
    P --> Q[Checklist Node]
    Q --> R[Compiler Node]
    R --> S[Markdown Study Guide]
```

### Components

1. **API Layer (`app/api/`)**: Defines endpoint routes (`/upload`, `/chat`, `/summary`, `/quiz`, `/exam-mode`). Handles incoming requests, formats data, and processes errors.
2. **Models (`app/models/schemas.py`)**: Declares Pydantic schemas for request validation and structured response output.
3. **Services (`app/services/`)**:
   - **PDF Loader**: Parses text content from uploaded PDFs and splits it using LangChain's semantic chunk splitters.
   - **Embeddings**: Initializes OpenAI embeddings.
   - **Retriever**: Manages FAISS vector indexes locally (loads, updates, queries).
   - **RAG Service**: Integrates document queries with OpenAI Chat Completions.
4. **LangGraph Workflow (`app/graph/exam_graph.py`)**: Models a multi-node exam preparation guide compiler. Each component is an independent node (utilizing LLM structured outputs) linked in sequence and compiled into a comprehensive study guide.
5. **Prompts (`app/prompts/`)**: Segregated module files defining custom prompts.

---

## Technology Stack

- **FastAPI**: Modern, fast web framework for building APIs with Python 3.11+.
- **LangChain**: Large Language Model framework for prompt management and structured schemas.
- **LangGraph**: Stateful, multi-actor workflow library used to construct the Exam Mode pipeline.
- **OpenAI API**: Powering semantic embeddings and contextual language responses (`gpt-4o-mini`).
- **FAISS**: High-performance local vector similarity store.
- **PyPDF**: PDF document parsing.
- **Pydantic v2**: Type validations and JSON serialization.

---

## Setup Instructions

### Prerequisites
- Python 3.11 or higher
- An active OpenAI API Key

### Step 1: Clone & Navigate
Place the project folder in your desired location:
```bash
cd ai_study_assistant
```

### Step 2: Create a Virtual Environment
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Copy `.env.example` to `.env` and fill in your details:
```bash
copy .env.example .env
```
Ensure you set your `OPENAI_API_KEY`:
```env
OPENAI_API_KEY=sk-proj-YourActualApiKeyHere
PORT=8000
HOST=0.0.0.0
VECTORSTORE_DIR=./vectorstore
UPLOADS_DIR=./uploads
```

### Step 5: Start the Server
Launch the FastAPI development server:
```bash
uvicorn app.main:app --reload
```
The application will start on `http://localhost:8000`. You can visit `http://localhost:8000/docs` to view the interactive Swagger documentation interface.

---

## API Documentation

### 1. Document Upload
- **Endpoint**: `POST /upload`
- **Payload**: Form-data containing key `file` (PDF)
- **Response**:
```json
{
  "message": "Document uploaded and processed successfully.",
  "filename": "lecture1.pdf",
  "chunk_count": 42,
  "status": "SUCCESS"
}
```

### 2. Question Answering (RAG)
- **Endpoint**: `POST /chat`
- **Request Body**:
```json
{
  "question": "What is the primary definition of recursion?"
}
```
- **Response**:
```json
{
  "answer": "Recursion is a programming technique where a function calls itself directly or indirectly to solve a problem...",
  "sources": [
    {
      "page_content": "Recursion occurs when a function is defined in terms of itself...",
      "metadata": { "source": "lecture1.pdf" }
    }
  ]
}
```

### 3. Summarization
- **Endpoint**: `POST /summary`
- **Request Body**:
```json
{
  "focus_area": "Base case and call stack mechanics"
}
```
- **Response**:
```json
{
  "summary": "The document details how recursion functions via a call stack. Key highlights include the critical importance of a base case to terminate execution...",
  "key_concepts": [
    "Base Case",
    "Call Stack",
    "Stack Overflow",
    "Tail Recursion"
  ]
}
```

### 4. Practice Quiz
- **Endpoint**: `POST /quiz`
- **Request Body**: Empty JSON `{}`
- **Response**:
```json
{
  "quiz": [
    {
      "id": 1,
      "question_text": "What happens if a recursive function does not reach a base case?",
      "options": [
        { "key": "A", "text": "It executes normally" },
        { "key": "B", "text": "It raises a StackOverflow / Infinite loop error" },
        { "key": "C", "text": "It converts to an iterative loop" },
        { "key": "D", "text": "None of the above" }
      ],
      "correct_option": "B",
      "explanation": "Without a terminating base case, recursive calls consume memory on the call stack until memory limit is exceeded."
    }
  ]
}
```

### 5. Exam Mode
- **Endpoint**: `POST /exam-mode`
- **Request Body**:
```json
{
  "focus_area": "Recursion"
}
```
- **Response**:
Returns a compiled response containing the `chapter_summary`, `important_topics`, a list of `quiz` MCQs, `short_questions`, a `revision_checklist`, and the fully formatted `study_guide_markdown`.

---

## LangGraph Workflow Details

The `/exam-mode` pipeline is structured using LangGraph's state machine.

1. **`router`**: Determines what options were requested and prepares state context.
2. **`summary`**: Runs an LLM call to draft a chapter summary.
3. **`topics`**: Extracts key concepts/definitions with importance briefs.
4. **`quiz`**: Generates 10 multiple-choice questions.
5. **`short_questions`**: Generates 5 short-answer evaluation questions.
6. **`checklist`**: Generates a revision checklist.
7. **`compiler`**: Takes output from all upstream nodes and formats a clean, Markdown-based study guide containing all the structured answers.

Each graph execution keeps track of its progress in the state dictionaries, allowing modularity, structured retries, and clean logging.

---

## Future Improvements

1. **Multimedia Support**: Integration with OCR (Tesseract or Vision LLMs) to process images and handwritten notes.
2. **Multi-User Partitioning**: Implement user sessions or API keys to isolate vector stores for different users.
3. **Hybrid Search**: Combine FAISS dense embeddings similarity search with BM25 sparse lexical search to increase retrieval accuracy.
4. **Source Highlighting**: Return exact page coordinates and page numbers of the PDF source.
5. **Analytics Dashboard**: Front-end metrics tracking student performance on quizzes.
