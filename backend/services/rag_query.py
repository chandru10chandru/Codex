from typing import List, Dict, Any
import logging
from langchain.schema import Document
from utils.embeddings import SupabaseVectorStore
from utils.gemini_client import generate_answer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGQueryService:
    """Service for retrieving and answering code-related queries"""
    
    def __init__(self):
        self.vector_store = SupabaseVectorStore()
    
    async def get_relevant_chunks(
        self, 
        query: str,
        user_id: str,
        limit: int = 5
    ) -> List[Document]:
        """Retrieve relevant code chunks from vector store"""
        # Filter by user_id and get top k most relevant chunks
        filter_dict = {"user_id": user_id}
        results = await self.vector_store.similarity_search_with_score(
            query=query,
            k=limit,
            filter=filter_dict
        )
        return results
    
    def format_context(self, chunks: List[Document]) -> str:
        """Format retrieved chunks into context for the LLM"""
        context = []
        for doc in chunks:
            metadata = doc.metadata
            context.append(
                f"File: {metadata['file_name']}\n"
                f"Content:\n{doc.page_content}\n"
                f"Code elements: {metadata.get('code_elements', [])}\n"
                "---\n"
            )
        return "\n".join(context)
        

async def answer_query(
    query: str,
    user_id: str,
    chunk_limit: int = 5
) -> Dict[str, Any]:
    """Answer a query using RAG"""
    service = RAGQueryService()
    
    # Get relevant chunks
    chunks = await service.get_relevant_chunks(
        query=query,
        user_id=user_id,
        limit=chunk_limit
    )
    
    if not chunks:
        return {
            "answer": "No relevant code found. Please try a different query "
                      "or upload some code first.",
            "sources": []
        }
    
    # Format context
    context = service.format_context(chunks)
    
    # Generate answer using Gemini
    answer = await generate_answer(query, context)
    
    # Format sources
    sources = []
    for doc in chunks:
        sources.append({
            "file_name": doc.metadata["file_name"],
            "file_path": doc.metadata["file_path"],
            "similarity": doc.metadata.get("score", 0)
        })
    
    return {
        "answer": answer,
        "sources": sources
    }
