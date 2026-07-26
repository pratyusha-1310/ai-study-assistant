import os
from typing import List
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from app.services.embeddings import get_embeddings_service

class RetrieverService:
    def __init__(self):
        self.embeddings = get_embeddings_service()
        self.vectorstore_dir = os.getenv("VECTORSTORE_DIR", "./vectorstore")
        self.db_path = os.path.join(self.vectorstore_dir, "faiss_index")

    def save_documents(self, documents: List[Document]) -> int:
        """
        Saves a list of Documents to the FAISS index. If the index already exists,
        it loads the index, appends/merges the new documents, and saves it.
        Returns the number of added document chunks.
        """
        if not documents:
            return 0
            
        # Ensure directories exist
        os.makedirs(self.vectorstore_dir, exist_ok=True)
        
        # Check if local FAISS database already exists
        if self._db_exists():
            vectorstore = FAISS.load_local(
                folder_path=self.db_path,
                embeddings=self.embeddings,
                allow_dangerous_deserialization=True
            )
            vectorstore.add_documents(documents)
        else:
            vectorstore = FAISS.from_documents(
                documents=documents,
                embedding=self.embeddings
            )
            
        # Persist index locally
        vectorstore.save_local(self.db_path)
        return len(documents)

    def retrieve_relevant_chunks(self, query: str, k: int = 5) -> List[Document]:
        """
        Retrieves the top k most relevant chunks from the FAISS database for a query.
        """
        if not self._db_exists():
            return []
            
        vectorstore = FAISS.load_local(
            folder_path=self.db_path,
            embeddings=self.embeddings,
            allow_dangerous_deserialization=True
        )
        
        # We can use similarity search or max marginal relevance (MMR)
        return vectorstore.similarity_search(query, k=k)

    def get_all_documents(self) -> List[Document]:
        """
        Retrieves all documents currently stored in the FAISS vector store.
        Useful for summarization, quiz generation, and exam prep.
        """
        if not self._db_exists():
            return []
            
        vectorstore = FAISS.load_local(
            folder_path=self.db_path,
            embeddings=self.embeddings,
            allow_dangerous_deserialization=True
        )
        
        # In FAISS, docstore contains all documents
        return list(vectorstore.docstore._dict.values())

    def _db_exists(self) -> bool:
        """
        Checks if the FAISS index files exist on disk.
        """
        index_file = os.path.join(self.db_path, "index.faiss")
        pkl_file = os.path.join(self.db_path, "index.pkl")
        return os.path.exists(index_file) and os.path.exists(pkl_file)
