"""
RAG Query Module for Codex
Handles natural language queries against codebase embeddings
"""

import time
from typing import List, Dict, Any, Optional
import numpy as np
from langchain_core.documents import Document

from .embeddings import create_embeddings, retrieve_similar_chunks
from .gemini_client import generate_answer_with_context

class QueryProcessor:
    """Processes natural language queries and generates responses"""
    
    def __init__(self):
        self.max_context_length = 4000  # Maximum context length for LLM
        self.min_relevance_threshold = 0.7  # Minimum relevance score for chunks
    
    async def process_query(
        self,
        query: str,
        user_id: str,
        context_limit: int = 5,
        include_code: bool = True
    ) -> Dict[str, Any]:
        """Process a natural language query"""
        
        # Step 1: Generate query embedding
        query_embedding = await create_embeddings(query)
        
        # Step 2: Retrieve relevant chunks
        relevant_chunks = await retrieve_similar_chunks(
            query_embedding=query_embedding,
            user_id=user_id,
            limit=context_limit * 2  # Get more chunks for better filtering
        )
        
        # Step 3: Filter and rank chunks
        filtered_chunks = self._filter_and_rank_chunks(
            chunks=relevant_chunks,
            query=query,
            limit=context_limit
        )
        
        # Step 4: Build context
        context = self._build_context(filtered_chunks, include_code)
        
        # Step 5: Generate answer using Gemini
        answer = await generate_answer_with_context(
            query=query,
            context=context,
            include_citations=True
        )
        
        # Step 6: Extract citations
        citations = self._extract_citations(filtered_chunks, answer)
        
        # Step 7: Calculate confidence score
        confidence_score = self._calculate_confidence_score(
            chunks=filtered_chunks,
            answer=answer
        )
        
        return {
            'answer': answer,
            'citations': citations,
            'chunks_retrieved': len(filtered_chunks),
            'confidence_score': confidence_score
        }
    
    def _filter_and_rank_chunks(
        self,
        chunks: List[Dict[str, Any]],
        query: str,
        limit: int
    ) -> List[Dict[str, Any]]:
        """Filter and rank chunks based on relevance"""
        
        # Filter chunks by relevance threshold
        filtered_chunks = [
            chunk for chunk in chunks
            if chunk.get('similarity_score', 0) >= self.min_relevance_threshold
        ]
        
        # Sort by similarity score (descending)
        filtered_chunks.sort(key=lambda x: x.get('similarity_score', 0), reverse=True)
        
        # Limit to requested number
        return filtered_chunks[:limit]
    
    def _build_context(self, chunks: List[Dict[str, Any]], include_code: bool) -> str:
        """Build context string from relevant chunks"""
        context_parts = []
        
        for i, chunk in enumerate(chunks):
            file_path = chunk.get('metadata', {}).get('file_path', 'Unknown')
            line_start = chunk.get('metadata', {}).get('line_start', 0)
            line_end = chunk.get('metadata', {}).get('line_end', 0)
            content_type = chunk.get('metadata', {}).get('content_type', 'code')
            
            # Build context entry
            context_entry = f"--- Source {i+1}: {file_path} (lines {line_start}-{line_end}) ---\n"
            
            if include_code or content_type in ['comment', 'docstring']:
                context_entry += f"{chunk['content']}\n"
            else:
                # For code chunks, include a summary instead of full content
                context_entry += f"[Code content from {file_path}]\n"
            
            context_parts.append(context_entry)
        
        return "\n".join(context_parts)
    
    def _extract_citations(self, chunks: List[Dict[str, Any]], answer: str) -> List[Dict[str, Any]]:
        """Extract citations from answer and map to chunks"""
        citations = []
        
        for chunk in chunks:
            citation = {
                'file_path': chunk.get('metadata', {}).get('file_path', 'Unknown'),
                'line_start': chunk.get('metadata', {}).get('line_start', 0),
                'line_end': chunk.get('metadata', {}).get('line_end', 0),
                'content': chunk['content'][:200] + "..." if len(chunk['content']) > 200 else chunk['content'],
                'relevance_score': chunk.get('similarity_score', 0)
            }
            citations.append(citation)
        
        return citations
    
    def _calculate_confidence_score(
        self,
        chunks: List[Dict[str, Any]],
        answer: str
    ) -> float:
        """Calculate confidence score based on chunk relevance and answer quality"""
        
        if not chunks:
            return 0.0
        
        # Base confidence on average similarity score of top chunks
        avg_similarity = sum(chunk.get('similarity_score', 0) for chunk in chunks) / len(chunks)
        
        # Adjust based on answer length and content
        answer_length_factor = min(len(answer) / 100, 1.0)  # Prefer longer answers
        
        # Adjust based on number of relevant chunks
        chunk_count_factor = min(len(chunks) / 3, 1.0)  # Prefer more chunks
        
        confidence = (avg_similarity * 0.6 + answer_length_factor * 0.2 + chunk_count_factor * 0.2)
        
        return min(confidence, 1.0)
    
    def _enhance_query(self, query: str) -> str:
        """Enhance query for better retrieval"""
        # Add context about code analysis
        enhanced_query = f"""
        Code analysis query: {query}
        
        Please provide information about:
        - Code structure and organization
        - Function and class definitions
        - Comments and documentation
        - Implementation details
        - Best practices and patterns
        """
        
        return enhanced_query.strip()

async def process_natural_language_query(
    query: str,
    user_id: str,
    context_limit: int = 5,
    include_code: bool = True
) -> Dict[str, Any]:
    """Main function to process natural language queries"""
    
    processor = QueryProcessor()
    
    # Enhance query for better results
    enhanced_query = processor._enhance_query(query)
    
    # Process the query
    result = await processor.process_query(
        query=enhanced_query,
        user_id=user_id,
        context_limit=context_limit,
        include_code=include_code
    )
    
    return result

async def get_code_summary(user_id: str, file_path: Optional[str] = None) -> Dict[str, Any]:
    """Get a summary of the codebase or specific file"""
    
    # Retrieve top chunks for summary
    summary_chunks = await retrieve_similar_chunks(
        query_embedding=await create_embeddings("code structure architecture overview"),
        user_id=user_id,
        limit=10
    )
    
    # Build context for summary
    context_parts = []
    for chunk in summary_chunks:
        file_path = chunk.get('metadata', {}).get('file_path', 'Unknown')
        content = chunk['content'][:300]  # Limit content length
        context_parts.append(f"File: {file_path}\n{content}\n")
    
    context = "\n".join(context_parts)
    
    # Generate summary
    summary_query = "Provide a comprehensive summary of this codebase, including main components, architecture, and key functionality."
    summary = await generate_answer_with_context(
        query=summary_query,
        context=context,
        include_citations=False
    )
    
    return {
        'summary': summary,
        'files_analyzed': len(set(chunk.get('metadata', {}).get('file_path', '') for chunk in summary_chunks)),
        'chunks_used': len(summary_chunks)
    }

async def find_similar_code(user_id: str, code_snippet: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Find similar code snippets in the codebase"""
    
    # Generate embedding for the code snippet
    snippet_embedding = await create_embeddings(code_snippet)
    
    # Retrieve similar chunks
    similar_chunks = await retrieve_similar_chunks(
        query_embedding=snippet_embedding,
        user_id=user_id,
        limit=limit
    )
    
    # Format results
    results = []
    for chunk in similar_chunks:
        result = {
            'file_path': chunk.get('metadata', {}).get('file_path', 'Unknown'),
            'line_start': chunk.get('metadata', {}).get('line_start', 0),
            'line_end': chunk.get('metadata', {}).get('line_end', 0),
            'content': chunk['content'],
            'similarity_score': chunk.get('similarity_score', 0)
        }
        results.append(result)
    
    return results

async def explain_code(user_id: str, file_path: str, line_start: int, line_end: int) -> Dict[str, Any]:
    """Explain specific code section"""
    
    # Retrieve chunks from the specific file and line range
    file_chunks = await retrieve_similar_chunks(
        query_embedding=await create_embeddings(f"code explanation {file_path}"),
        user_id=user_id,
        limit=20
    )
    
    # Filter chunks from the specific file and line range
    relevant_chunks = [
        chunk for chunk in file_chunks
        if (chunk.get('metadata', {}).get('file_path') == file_path and
            chunk.get('metadata', {}).get('line_start', 0) >= line_start and
            chunk.get('metadata', {}).get('line_end', 0) <= line_end)
    ]
    
    if not relevant_chunks:
        return {
            'explanation': "No relevant code found for the specified location.",
            'code_snippet': "",
            'context': ""
        }
    
    # Build context
    context_parts = []
    for chunk in relevant_chunks:
        context_parts.append(chunk['content'])
    
    context = "\n".join(context_parts)
    
    # Generate explanation
    explanation_query = f"Explain this code from {file_path} (lines {line_start}-{line_end}):\n\n{context}"
    explanation = await generate_answer_with_context(
        query=explanation_query,
        context=context,
        include_citations=False
    )
    
    return {
        'explanation': explanation,
        'code_snippet': context,
        'context': f"File: {file_path}, Lines: {line_start}-{line_end}"
    }
