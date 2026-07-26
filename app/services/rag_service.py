import os
from typing import List, Dict, Any, Tuple
from langchain_openai import ChatOpenAI
from langchain_core.documents import Document
from app.services.retriever import RetrieverService
from app.prompts.qa_prompt import QA_PROMPT
from app.prompts.summary_prompt import SUMMARY_PROMPT
from app.prompts.quiz_prompt import QUIZ_PROMPT
from app.models.schemas import ChatResponse, SourceDocument, SummaryResponse, QuizResponse

class RAGService:
    def __init__(self):
        self.retriever = RetrieverService()
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set.")
        
        # Primary chat model config
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.0,
            openai_api_key=self.api_key
        )

    def answer_question(self, question: str) -> ChatResponse:
        """
        Retrieves relevant document chunks and answers the user's question.
        Enforces answering strictly from context.
        """
        # 1. Retrieve context
        relevant_docs = self.retriever.retrieve_relevant_chunks(question, k=5)
        if not relevant_docs:
            return ChatResponse(
                answer="No study materials have been uploaded yet. Please upload a PDF document first.",
                sources=[]
            )
            
        context = "\n\n".join([doc.page_content for doc in relevant_docs])
        
        # 2. Build and run prompt
        chain = QA_PROMPT | self.llm
        response = chain.invoke({
            "context": context,
            "question": question
        })
        
        # 3. Format sources
        sources = [
            SourceDocument(
                page_content=doc.page_content,
                metadata=doc.metadata
            )
            for doc in relevant_docs
        ]
        
        return ChatResponse(
            answer=response.content,
            sources=sources
        )

    def generate_summary(self, focus_area: str = None) -> SummaryResponse:
        """
        Loads all uploaded text chunks and generates a structured summary with key concepts.
        """
        all_docs = self.retriever.get_all_documents()
        if not all_docs:
            return SummaryResponse(
                summary="No study materials have been uploaded yet. Please upload a PDF document first.",
                key_concepts=[]
            )
            
        # Compile all documents or first 15 chunks to avoid exceeding prompt limit
        # (Usually 15,000 words is safe for gpt-4o-mini context window of 128k, but let's cap at 20 chunks)
        docs_to_use = all_docs[:20]
        context = "\n\n".join([doc.page_content for doc in docs_to_use])
        
        focus_instruction = f" Focus specifically on: {focus_area}." if focus_area else ""
        
        # Use LangChain structured output to enforce SummaryResponse schema
        structured_llm = self.llm.with_structured_output(SummaryResponse)
        chain = SUMMARY_PROMPT | structured_llm
        
        result = chain.invoke({
            "context": context,
            "focus_instruction": focus_instruction
        })
        
        return result

    def generate_quiz(self) -> QuizResponse:
        """
        Loads uploaded text chunks and generates a quiz of exactly 10 MCQs.
        """
        all_docs = self.retriever.get_all_documents()
        if not all_docs:
            return QuizResponse(quiz=[])
            
        # Grab up to 20 chunks of document context
        docs_to_use = all_docs[:20]
        context = "\n\n".join([doc.page_content for doc in docs_to_use])
        
        # Use LangChain structured output to enforce QuizResponse schema
        structured_llm = self.llm.with_structured_output(QuizResponse)
        chain = QUIZ_PROMPT | structured_llm
        
        result = chain.invoke({
            "context": context
        })
        
        return result
