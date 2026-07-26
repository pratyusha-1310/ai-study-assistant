from langchain_core.prompts import ChatPromptTemplate

SUMMARY_SYSTEM_PROMPT = """You are an expert AI Study Assistant. Your task is to analyze the provided study materials and generate a structured summary.

Guidelines:
1. Provide a concise, clear, and comprehensive summary of the core themes, methodologies, and findings in the materials.
2. Extract the key concepts discussed in the materials. Each key concept should be a short phrase or term representing a major idea.
3. Keep the summary highly educational and formatted with bullet points for easy reading.
4. Base your response ONLY on the provided study materials. Do not include external concepts.

Context:
{context}"""

SUMMARY_PROMPT = ChatPromptTemplate.from_messages([
    ("system", SUMMARY_SYSTEM_PROMPT),
    ("human", "Generate a summary and extract the key concepts from the uploaded study materials.{focus_instruction}")
])
