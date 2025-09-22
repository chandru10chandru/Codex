from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import time

from routes.auth import verify_token
from modules.rag_query import process_natural_language_query

router = APIRouter()

# Pydantic models
class QueryRequest(BaseModel):
    query: str
    context_limit: Optional[int] = 5  # Number of relevant chunks to retrieve
    include_code: Optional[bool] = True  # Whether to include code snippets in response

class Citation(BaseModel):
    file_path: str
    line_start: int
    line_end: int
    content: str
    relevance_score: float

class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]
    query_time: float
    chunks_retrieved: int
    confidence_score: float

class QueryHistory(BaseModel):
    query: str
    timestamp: float
    response_length: int

@router.post("/", response_model=QueryResponse)
async def process_query(
    query_request: QueryRequest,
    current_user_email: str = Depends(verify_token)
):
    """
    Process natural language queries against uploaded codebases
    """
    if not query_request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )
    
    if len(query_request.query) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Query too long (max 1000 characters)"
        )
    
    try:
        start_time = time.time()
        
        # Process the query using RAG query module
        result = await process_natural_language_query(
            query=query_request.query,
            user_id=current_user_email,
            context_limit=query_request.context_limit,
            include_code=query_request.include_code
        )
        
        query_time = time.time() - start_time
        
        # Convert citations to proper format
        citations = [
            Citation(
                file_path=citation["file_path"],
                line_start=citation["line_start"],
                line_end=citation["line_end"],
                content=citation["content"],
                relevance_score=citation["relevance_score"]
            )
            for citation in result["citations"]
        ]
        
        return QueryResponse(
            answer=result["answer"],
            citations=citations,
            query_time=query_time,
            chunks_retrieved=result["chunks_retrieved"],
            confidence_score=result["confidence_score"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )

@router.get("/history")
async def get_query_history(
    limit: int = 10,
    current_user_email: str = Depends(verify_token)
):
    """
    Get user's query history
    """
    # TODO: Implement query history storage and retrieval
    # This would typically involve querying a database for user's past queries
    
    # Placeholder response
    return {
        "queries": [],
        "total_count": 0,
        "message": "Query history not yet implemented"
    }

@router.post("/feedback")
async def submit_feedback(
    query_id: str,
    rating: int,  # 1-5 scale
    feedback_text: Optional[str] = None,
    current_user_email: str = Depends(verify_token)
):
    """
    Submit feedback for a query response
    """
    if rating < 1 or rating > 5:
        raise HTTPException(
            status_code=400,
            detail="Rating must be between 1 and 5"
        )
    
    # TODO: Implement feedback storage
    # This would typically involve storing feedback in a database
    
    return {
        "message": "Feedback submitted successfully",
        "query_id": query_id,
        "rating": rating
    }

@router.get("/suggestions")
async def get_query_suggestions(
    current_user_email: str = Depends(verify_token)
):
    """
    Get suggested queries based on user's codebase
    """
    # TODO: Implement query suggestions
    # This could analyze the user's uploaded code to suggest relevant queries
    
    suggestions = [
        "What does the main function do?",
        "How is authentication implemented?",
        "What are the main API endpoints?",
        "How is error handling done?",
        "What are the key data models?",
        "How is the database configured?",
        "What testing frameworks are used?",
        "How is logging implemented?"
    ]
    
    return {
        "suggestions": suggestions,
        "message": "Query suggestions based on your codebase"
    }