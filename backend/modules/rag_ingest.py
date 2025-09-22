"""
RAG Ingestion Module for Codex
Handles processing of uploaded zip files and GitHub repositories
"""

import os
import zipfile
import tempfile
import time
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
try:
    import git
except ImportError:
    git = None
import requests
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from .embeddings import create_embeddings, store_embeddings
from .gemini_client import generate_code_summary

# Supported file extensions for code analysis
CODE_EXTENSIONS = {
    '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h', '.hpp',
    '.cs', '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.scala', '.r',
    '.m', '.mm', '.pl', '.sh', '.bash', '.zsh', '.fish', '.ps1', '.bat',
    '.sql', '.html', '.css', '.scss', '.sass', '.less', '.vue', '.svelte',
    '.dart', '.lua', '.vim', '.yaml', '.yml', '.json', '.xml', '.toml',
    '.ini', '.cfg', '.conf', '.dockerfile', '.makefile', '.cmake'
}

# File patterns to ignore
IGNORE_PATTERNS = {
    'node_modules', '.git', '__pycache__', '.pytest_cache', '.venv', 'venv',
    'env', '.env', 'dist', 'build', '.next', '.nuxt', 'target', 'bin', 'obj',
    '.idea', '.vscode', '.vs', '*.log', '*.tmp', '*.temp', '.DS_Store',
    'Thumbs.db', '*.pyc', '*.pyo', '*.pyd', '.coverage', 'htmlcov'
}

class CodeProcessor:
    """Processes code files and extracts meaningful content"""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def extract_code_content(self, file_path: str) -> Dict[str, Any]:
        """Extract content from a code file"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Extract comments and docstrings
            comments = self._extract_comments(file_path, content)
            docstrings = self._extract_docstrings(file_path, content)
            functions = self._extract_functions(file_path, content)
            classes = self._extract_classes(file_path, content)
            
            return {
                'file_path': file_path,
                'content': content,
                'comments': comments,
                'docstrings': docstrings,
                'functions': functions,
                'classes': classes,
                'file_size': len(content),
                'line_count': len(content.split('\n'))
            }
        
        except Exception as e:
            print(f"Error processing file {file_path}: {str(e)}")
            return None
    
    def _extract_comments(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Extract comments from code"""
        comments = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('/*'):
                comments.append({
                    'line_number': i + 1,
                    'content': stripped,
                    'type': 'comment'
                })
        
        return comments
    
    def _extract_docstrings(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Extract docstrings from Python files"""
        if not file_path.endswith('.py'):
            return []
        
        docstrings = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            if '"""' in line or "'''" in line:
                # Simple docstring detection
                docstrings.append({
                    'line_number': i + 1,
                    'content': line.strip(),
                    'type': 'docstring'
                })
        
        return docstrings
    
    def _extract_functions(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Extract function definitions"""
        functions = []
        
        # Python functions
        if file_path.endswith('.py'):
            func_pattern = r'def\s+(\w+)\s*\([^)]*\):'
            for match in re.finditer(func_pattern, content):
                functions.append({
                    'name': match.group(1),
                    'line_number': content[:match.start()].count('\n') + 1,
                    'type': 'function'
                })
        
        # JavaScript functions
        elif file_path.endswith(('.js', '.ts', '.jsx', '.tsx')):
            func_pattern = r'(?:function\s+(\w+)|const\s+(\w+)\s*=\s*(?:async\s+)?\(|(\w+)\s*:\s*(?:async\s+)?\()'
            for match in re.finditer(func_pattern, content):
                func_name = match.group(1) or match.group(2) or match.group(3)
                if func_name:
                    functions.append({
                        'name': func_name,
                        'line_number': content[:match.start()].count('\n') + 1,
                        'type': 'function'
                    })
        
        return functions
    
    def _extract_classes(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Extract class definitions"""
        classes = []
        
        # Python classes
        if file_path.endswith('.py'):
            class_pattern = r'class\s+(\w+)(?:\([^)]*\))?:'
            for match in re.finditer(class_pattern, content):
                classes.append({
                    'name': match.group(1),
                    'line_number': content[:match.start()].count('\n') + 1,
                    'type': 'class'
                })
        
        # JavaScript classes
        elif file_path.endswith(('.js', '.ts', '.jsx', '.tsx')):
            class_pattern = r'class\s+(\w+)(?:\s+extends\s+\w+)?\s*{'
            for match in re.finditer(class_pattern, content):
                classes.append({
                    'name': match.group(1),
                    'line_number': content[:match.start()].count('\n') + 1,
                    'type': 'class'
                })
        
        return classes
    
    def should_process_file(self, file_path: str) -> bool:
        """Check if file should be processed"""
        path = Path(file_path)
        
        # Check file extension
        if path.suffix.lower() not in CODE_EXTENSIONS:
            return False
        
        # Check ignore patterns
        for pattern in IGNORE_PATTERNS:
            if pattern in str(path):
                return False
        
        return True
    
    def create_chunks(self, file_data: Dict[str, Any]) -> List[Document]:
        """Create semantic chunks from file data"""
        chunks = []
        
        # Create chunks from main content
        content_chunks = self.text_splitter.split_text(file_data['content'])
        
        for i, chunk_content in enumerate(content_chunks):
            # Calculate line numbers for this chunk
            lines_before = file_data['content'][:file_data['content'].find(chunk_content)].count('\n')
            line_start = lines_before + 1
            line_end = line_start + chunk_content.count('\n')
            
            chunk = Document(
                page_content=chunk_content,
                metadata={
                    'file_path': file_data['file_path'],
                    'chunk_index': i,
                    'line_start': line_start,
                    'line_end': line_end,
                    'file_type': Path(file_data['file_path']).suffix,
                    'content_type': 'code'
                }
            )
            chunks.append(chunk)
        
        # Create chunks from comments and docstrings
        for comment in file_data['comments']:
            chunk = Document(
                page_content=comment['content'],
                metadata={
                    'file_path': file_data['file_path'],
                    'line_number': comment['line_number'],
                    'content_type': 'comment',
                    'type': comment['type']
                }
            )
            chunks.append(chunk)
        
        # Create chunks from docstrings
        for docstring in file_data['docstrings']:
            chunk = Document(
                page_content=docstring['content'],
                metadata={
                    'file_path': file_data['file_path'],
                    'line_number': docstring['line_number'],
                    'content_type': 'docstring',
                    'type': docstring['type']
                }
            )
            chunks.append(chunk)
        
        return chunks

async def process_zip_file(zip_path: str, user_id: str, temp_dir: str) -> Dict[str, Any]:
    """Process uploaded zip file"""
    start_time = time.time()
    processor = CodeProcessor()
    files_processed = 0
    total_chunks = 0
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Extract all files
            zip_ref.extractall(temp_dir)
            
            # Process all extracted files
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    
                    if processor.should_process_file(file_path):
                        # Extract content from file
                        file_data = processor.extract_code_content(file_path)
                        
                        if file_data:
                            # Create chunks
                            chunks = processor.create_chunks(file_data)
                            
                            # Generate embeddings and store
                            for chunk in chunks:
                                embedding = await create_embeddings(chunk.page_content)
                                await store_embeddings(
                                    content=chunk.page_content,
                                    embedding=embedding,
                                    metadata=chunk.metadata,
                                    user_id=user_id
                                )
                                total_chunks += 1
                            
                            files_processed += 1
        
        processing_time = time.time() - start_time
        
        return {
            'files_processed': files_processed,
            'chunks_created': total_chunks,
            'processing_time': processing_time
        }
    
    except Exception as e:
        raise Exception(f"Error processing zip file: {str(e)}")

async def process_github_repo(repo_url: str, branch: str, access_token: Optional[str], user_id: str) -> Dict[str, Any]:
    """Process GitHub repository"""
    start_time = time.time()
    processor = CodeProcessor()
    files_processed = 0
    total_chunks = 0
    
    try:
        # Check if git is available
        if git is None:
            raise Exception("GitPython is not installed. Please install it with: pip install GitPython")
        
        # Clone repository to temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            # Prepare git URL with token if provided
            if access_token:
                # Insert token into URL
                if 'github.com' in repo_url:
                    repo_url = repo_url.replace('https://github.com/', f'https://{access_token}@github.com/')
            
            # Clone repository
            repo = git.Repo.clone_from(repo_url, temp_dir, branch=branch)
            
            # Process all files in repository
            for root, dirs, files in os.walk(temp_dir):
                # Skip .git directory
                if '.git' in dirs:
                    dirs.remove('.git')
                
                for file in files:
                    file_path = os.path.join(root, file)
                    
                    if processor.should_process_file(file_path):
                        # Extract content from file
                        file_data = processor.extract_code_content(file_path)
                        
                        if file_data:
                            # Create chunks
                            chunks = processor.create_chunks(file_data)
                            
                            # Generate embeddings and store
                            for chunk in chunks:
                                embedding = await create_embeddings(chunk.page_content)
                                await store_embeddings(
                                    content=chunk.page_content,
                                    embedding=embedding,
                                    metadata=chunk.metadata,
                                    user_id=user_id
                                )
                                total_chunks += 1
                            
                            files_processed += 1
        
        processing_time = time.time() - start_time
        
        return {
            'files_processed': files_processed,
            'chunks_created': total_chunks,
            'processing_time': processing_time
        }
    
    except Exception as e:
        raise Exception(f"Error processing GitHub repository: {str(e)}")

async def process_single_file(file_path: str, user_id: str) -> Dict[str, Any]:
    """Process a single file"""
    processor = CodeProcessor()
    
    if not processor.should_process_file(file_path):
        raise ValueError(f"File type not supported: {file_path}")
    
    # Extract content from file
    file_data = processor.extract_code_content(file_path)
    
    if not file_data:
        raise ValueError(f"Could not extract content from file: {file_path}")
    
    # Create chunks
    chunks = processor.create_chunks(file_data)
    
    # Generate embeddings and store
    for chunk in chunks:
        embedding = await create_embeddings(chunk.page_content)
        await store_embeddings(
            content=chunk.page_content,
            embedding=embedding,
            metadata=chunk.metadata,
            user_id=user_id
        )
    
    return {
        'file_processed': file_path,
        'chunks_created': len(chunks)
    }
