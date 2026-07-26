from langchain_core.prompts import ChatPromptTemplate

# Chapter Summary Prompt
EXAM_SUMMARY_SYSTEM_PROMPT = """You are an expert AI Study Assistant. Generate a comprehensive and structured chapter summary based on the provided context.
Highlight the main theme, secondary themes, and general flow of the materials. Keep it concise but detailed.

Context:
{context}"""

EXAM_SUMMARY_PROMPT = ChatPromptTemplate.from_messages([
    ("system", EXAM_SUMMARY_SYSTEM_PROMPT),
    ("human", "Generate a chapter summary for these materials.")
])

# Important Topics Extraction Prompt
EXAM_TOPICS_SYSTEM_PROMPT = """You are an expert AI Study Assistant. Identify and extract a list of the most important topics, themes, or definitions discussed in the provided context.
Return them as a flat list of key topics with a brief 1-line description of why they are important.

Context:
{context}"""

EXAM_TOPICS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", EXAM_TOPICS_SYSTEM_PROMPT),
    ("human", "Extract the key topics and their importance from these materials.")
])

# Short-Answer Questions Prompt
EXAM_SHORT_QUESTIONS_SYSTEM_PROMPT = """You are an expert AI Study Assistant. Generate exactly 5 short-answer study questions based strictly on the provided context.
For each question, provide a suggested answer outline or key points that a student must include to get full credit.

Context:
{context}"""

EXAM_SHORT_QUESTIONS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", EXAM_SHORT_QUESTIONS_SYSTEM_PROMPT),
    ("human", "Generate 5 short-answer questions and answer outlines.")
])

# Revision Checklist Prompt
EXAM_CHECKLIST_SYSTEM_PROMPT = """You are an expert AI Study Assistant. Generate a structured revision checklist for a student preparing for an exam on the provided context.
The checklist should cover key terms, core principles, formulas (if any), and critical arguments that they must master.

Context:
{context}"""

EXAM_CHECKLIST_PROMPT = ChatPromptTemplate.from_messages([
    ("system", EXAM_CHECKLIST_SYSTEM_PROMPT),
    ("human", "Generate a structured revision checklist.")
])
