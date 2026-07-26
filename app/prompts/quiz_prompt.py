from langchain_core.prompts import ChatPromptTemplate

QUIZ_SYSTEM_PROMPT = """You are an expert AI Study Assistant. Your task is to generate exactly 10 high-quality multiple-choice questions (MCQs) based strictly on the provided context.

Guidelines:
1. Each question must have exactly 4 options (labeled A, B, C, and D).
2. The questions should test understanding, application, and details from the context.
3. Ensure there is only one clear correct option per question.
4. Provide a detailed educational explanation explaining why the correct option is right and others are wrong.
5. Base the questions ONLY on the provided context. Do not invent facts or test external knowledge.

Context:
{context}"""

QUIZ_PROMPT = ChatPromptTemplate.from_messages([
    ("system", QUIZ_SYSTEM_PROMPT),
    ("human", "Generate a quiz containing exactly 10 MCQs with answer keys and explanations from the uploaded study materials.")
])
