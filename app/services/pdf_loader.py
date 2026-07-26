import os
from typing import List
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

class PDFLoaderService:
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """
        Extracts all raw text content from a PDF file using PyPDF.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found at path: {file_path}")
        
        reader = PdfReader(file_path)
        extracted_text = []
        
        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                extracted_text.append(text)
                
        full_text = "\n\n".join(extracted_text)
        if not full_text.strip():
            raise ValueError("The uploaded PDF appears to be empty or contains scanned images only (no text extractable).")
            
        return full_text

    @classmethod
    def load_and_split(
        cls, 
        file_path: str, 
        chunk_size: int = 1000, 
        chunk_overlap: int = 200
    ) -> List[Document]:
        """
        Loads PDF, extracts text, and returns a list of split Document objects.
        """
        filename = os.path.basename(file_path)
        raw_text = cls.extract_text_from_pdf(file_path)
        
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            is_separator_regex=False
        )
        
        # We split the text and attach metadata about the source file
        chunks = splitter.create_documents(
            texts=[raw_text],
            metadatas=[{"source": filename}]
        )
        
        return chunks
