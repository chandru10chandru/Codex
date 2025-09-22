import os
from typing import List, Dict, Any
import magic
import logging
from langchain.text_splitter import RecursiveCharacterTextSplitter
from utils.embeddings import SupabaseVectorStore
from utils.gemini_client import extract_code_elements

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGIngestService:
    def __init__(self):
        self.vector_store = SupabaseVectorStore()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
    
    async def read_file_content(self, file_path: str) -> str:
        """Read file content and detect encoding"""
        # Use python-magic to detect file encoding
        blob = magic.from_file(file_path, mime=True)
        encoding = 'utf-8'  # default
        if 'charset=' in blob:
            encoding = blob.split('charset=')[-1]
        
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            # Fallback to reading as bytes if unicode fails
            with open(file_path, 'rb') as f:
                return f.read().decode('utf-8', errors='ignore')

    async def process_code_file(self, file_path: str, user_id: str) -> Dict[str, Any]:
        """Process a single code file"""
        content = await self.read_file_content(file_path)
        
        # Extract code elements (functions, classes, docstrings)
        code_elements = await extract_code_elements(content)
        
        # Split into chunks
        chunks = self.text_splitter.split_text(content)
        
        # Store in vector DB with metadata
        doc_id = f"{user_id}:{os.path.basename(file_path)}"
        metadata = {
            "user_id": user_id,
            "file_path": file_path,
            "file_name": os.path.basename(file_path),
            "code_elements": code_elements
        }
        
        # Store chunks with embeddings
        await self.vector_store.add_texts(
            texts=chunks,
            metadatas=[metadata for _ in chunks],
            ids=[f"{doc_id}_{i}" for i in range(len(chunks))]
        )
        
        return {
            "file_path": file_path,
            "chunk_count": len(chunks),
            "code_elements": len(code_elements)
        }


async def process_code_files(file_paths: List[str], user_id: str) -> Dict[str, Any]:
    """Process multiple code files and store in vector DB"""
    ingest_service = RAGIngestService()
    results = []
    total_chunks = 0
    
    for file_path in file_paths:
        result = await ingest_service.process_code_file(file_path, user_id)
        results.append(result)
        total_chunks += result["chunk_count"]
    
    return {
        "processed_files": len(results),
        "total_chunks": total_chunks,
        "file_results": results
    }
