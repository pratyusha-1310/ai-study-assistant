import os
from typing import List, Dict, Any, TypedDict, Optional
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

# Import schemas and prompts
from app.models.schemas import MCQQuestion, ShortAnswerQuestion
from app.prompts.exam_prompt import (
    EXAM_SUMMARY_PROMPT,
    EXAM_TOPICS_PROMPT,
    EXAM_SHORT_QUESTIONS_PROMPT,
    EXAM_CHECKLIST_PROMPT
)
from app.prompts.quiz_prompt import QUIZ_PROMPT
from app.models.schemas import QuizResponse

# Pydantic models for structured nodes in LangGraph
class TopicList(BaseModel):
    topics: List[str] = Field(..., description="List of key topics extracted from the context, each with a brief importance description.")

class ShortAnswerQuestionsList(BaseModel):
    questions: List[ShortAnswerQuestion] = Field(..., description="List of exactly 5 short-answer questions with suggested answers.")

class ChecklistList(BaseModel):
    items: List[str] = Field(..., description="List of key revision concepts, definitions, and formulas.")

# Define the LangGraph state
class ExamState(TypedDict):
    context: str
    focus_area: Optional[str]
    intent: str
    chapter_summary: str
    important_topics: List[str]
    quiz: List[MCQQuestion]
    short_questions: List[ShortAnswerQuestion]
    revision_checklist: List[str]
    study_guide_markdown: str

class ExamGraphBuilder:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set.")
            
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.2,
            openai_api_key=self.api_key
        )

    def router_node(self, state: ExamState) -> Dict[str, Any]:
        """
        Intent Router Node: Inspects user request/context and decides routing configuration.
        """
        # Determine intent (e.g. general study guide compilation)
        intent = "generate_full_guide"
        return {"intent": intent}

    def summary_node(self, state: ExamState) -> Dict[str, Any]:
        """
        Summary Node: Generates the comprehensive chapter summary.
        """
        context = state.get("context", "")
        chain = EXAM_SUMMARY_PROMPT | self.llm
        response = chain.invoke({"context": context})
        return {"chapter_summary": response.content}

    def topic_extraction_node(self, state: ExamState) -> Dict[str, Any]:
        """
        Topic Extraction Node: Identifies and extracts key topics with description.
        """
        context = state.get("context", "")
        structured_llm = self.llm.with_structured_output(TopicList)
        chain = EXAM_TOPICS_PROMPT | structured_llm
        result = chain.invoke({"context": context})
        return {"important_topics": result.topics}

    def quiz_generation_node(self, state: ExamState) -> Dict[str, Any]:
        """
        Quiz Generation Node: Generates exactly 10 MCQs.
        """
        context = state.get("context", "")
        structured_llm = self.llm.with_structured_output(QuizResponse)
        chain = QUIZ_PROMPT | structured_llm
        result = chain.invoke({"context": context})
        return {"quiz": result.quiz}

    def question_generation_node(self, state: ExamState) -> Dict[str, Any]:
        """
        Question Generation Node: Generates 5 short-answer questions.
        """
        context = state.get("context", "")
        structured_llm = self.llm.with_structured_output(ShortAnswerQuestionsList)
        chain = EXAM_SHORT_QUESTIONS_PROMPT | structured_llm
        result = chain.invoke({"context": context})
        return {"short_questions": result.questions}

    def revision_checklist_node(self, state: ExamState) -> Dict[str, Any]:
        """
        Revision Checklist Node: Generates a revision checklist.
        """
        context = state.get("context", "")
        structured_llm = self.llm.with_structured_output(ChecklistList)
        chain = EXAM_CHECKLIST_PROMPT | structured_llm
        result = chain.invoke({"context": context})
        return {"revision_checklist": result.items}

    def compiler_node(self, state: ExamState) -> Dict[str, Any]:
        """
        Compiler Node: Combines outputs from all nodes into a unified Markdown study guide.
        """
        summary = state.get("chapter_summary", "")
        
        topics_str = "\n".join([f"- **{topic}**" if ":" not in topic else f"- {topic}" for topic in state.get("important_topics", [])])
        
        quiz_list = state.get("quiz", [])
        quiz_str = ""
        for i, q in enumerate(quiz_list, 1):
            options_str = "\n".join([f"  {opt.key}. {opt.text}" for opt in q.options])
            quiz_str += f"### Q{i}: {q.question_text}\n{options_str}\n\n**Correct Option**: {q.correct_option}\n\n*Explanation*: {q.explanation}\n\n"
            
        short_q_list = state.get("short_questions", [])
        short_q_str = ""
        for i, sq in enumerate(short_q_list, 1):
            short_q_str += f"### Q{i}: {sq.question}\n**Suggested Answer Outline**:\n{sq.suggested_answer_outline}\n\n"
            
        checklist_str = "\n".join([f"- [ ] {item}" for item in state.get("revision_checklist", [])])
        
        markdown_guide = f"""# AI Study Assistant - Exam Preparation Guide

## 1. Chapter Summary
{summary}

---

## 2. Important Topics
{topics_str}

---

## 3. Revision Checklist
{checklist_str}

---

## 4. Practice Quiz (10 MCQs)
{quiz_str}

---

## 5. Short-Answer Questions
{short_q_str}
"""
        return {"study_guide_markdown": markdown_guide}

    def build_graph(self):
        """
        Builds and compiles the StateGraph workflow.
        """
        workflow = StateGraph(ExamState)
        
        # Add all nodes
        workflow.add_node("router", self.router_node)
        workflow.add_node("summary", self.summary_node)
        workflow.add_node("topics", self.topic_extraction_node)
        workflow.add_node("quiz", self.quiz_generation_node)
        workflow.add_node("short_questions", self.question_generation_node)
        workflow.add_node("checklist", self.revision_checklist_node)
        workflow.add_node("compiler", self.compiler_node)
        
        # Define execution flow
        workflow.set_entry_point("router")
        
        # Sequentially progress through nodes
        workflow.add_edge("router", "summary")
        workflow.add_edge("summary", "topics")
        workflow.add_edge("topics", "quiz")
        workflow.add_edge("quiz", "short_questions")
        workflow.add_edge("short_questions", "checklist")
        workflow.add_edge("checklist", "compiler")
        workflow.add_edge("compiler", END)
        
        return workflow.compile()
