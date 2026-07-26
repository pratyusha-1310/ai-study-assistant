import os
from langchain_openai import OpenAIEmbeddings

def get_embeddings_service() -> OpenAIEmbeddings:
    """
    Initializes and returns the OpenAI Embeddings model.
    Uses 'text-embedding-3-small' as the default model.
    """
    # Ensure API key is set
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set.")
        
    return OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=api_key
    )
