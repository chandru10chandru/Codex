from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from pydantic import BaseModel, HttpUrl
from typing import Optional
import zipfile
import tempfile
import os
import shutil
import logging
from pathlib import Path

from routes.auth import verify_token
from modules.rag_ingest import process_zip_file, process_github_repo

logger = logging.getLogger(__name__)

router = APIRouter()

# Pydantic models
class GitHubRepoRequest(BaseModel):
    repo_url: HttpUrl
    branch: Optional[str] = "main"
    access_token: Optional[str] = None

class UploadResponse(BaseModel):
    message: str
    files_processed: int
    chunks_created: int
    processing_time: float

@router.post("/zip", response_model=UploadResponse)
async def upload_zip_file(
    file: UploadFile = File(...),
    current_user_email: str = Depends(verify_token)
):
    """
    Upload and process a zip file containing code
    """
    if not file.filename.endswith('.zip'):
        raise HTTPException(
            status_code=400,
            detail="File must be a zip archive"
        )
    
    try:
        # Create temporary directory for extraction
        with tempfile.TemporaryDirectory() as temp_dir:
            # Save uploaded file
            zip_path = os.path.join(temp_dir, file.filename)
            with open(zip_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            # Process the zip file using RAG ingestion module
            result = await process_zip_file(
                zip_path=zip_path,
                user_id=current_user_email,
                temp_dir=temp_dir
            )
            
            return UploadResponse(
                message="Zip file processed successfully",
                files_processed=result["files_processed"],
                chunks_created=result["chunks_created"],
                processing_time=result["processing_time"]
            )
    
    except zipfile.BadZipFile:
        raise HTTPException(
            status_code=400,
            detail="Invalid zip file"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing zip file: {str(e)}"
        )

@router.post("/github", response_model=UploadResponse)
async def connect_github_repo(
    repo_request: GitHubRepoRequest,
    current_user_email: str = Depends(verify_token)
):
    """
    Connect and process a GitHub repository
    """
    try:
        # Process the GitHub repository using RAG ingestion module
        result = await process_github_repo(
            repo_url=str(repo_request.repo_url),
            branch=repo_request.branch,
            access_token=repo_request.access_token,
            user_id=current_user_email
        )
        
        return UploadResponse(
            message="GitHub repository processed successfully",
            files_processed=result["files_processed"],
            chunks_created=result["chunks_created"],
            processing_time=result["processing_time"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing GitHub repository: {str(e)}"
        )

@router.get("/status/{upload_id}")
async def get_upload_status(
    upload_id: str,
    current_user_email: str = Depends(verify_token)
):
    """
    Get the status of an upload/processing job
    """
    # TODO: Implement upload status tracking
    # This would typically involve checking a job queue or database
    # For now, return a placeholder response
    
    return {
        "upload_id": upload_id,
        "status": "completed",  # pending, processing, completed, failed
        "progress": 100,
        "message": "Upload processing completed"
    }

@router.delete("/{upload_id}")
async def delete_upload(
    upload_id: str,
    current_user_email: str = Depends(verify_token)
):
    """
    Delete an uploaded codebase and its associated data
    """
    # TODO: Implement deletion of codebase data from vector database
    # This would involve removing all chunks associated with the upload_id
    
    return {
        "message": f"Upload {upload_id} deleted successfully",
        "upload_id": upload_id
    }