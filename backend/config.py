"""
Configuration settings for Codex backend
"""

import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application settings"""
    
    # Application
    APP_NAME: str = "Codex API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    
    # Database
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_ANON_KEY: str = os.getenv("SUPABASE_ANON_KEY", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    
    # AI Services
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # CORS
    ALLOWED_ORIGINS: List[str] = os.getenv(
        "ALLOWED_ORIGINS", 
        "http://localhost:3000,http://localhost:8080"
    ).split(",")
    
    # File Upload
    MAX_FILE_SIZE: str = os.getenv("MAX_FILE_SIZE", "100MB")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # RAG Settings
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    MAX_CONTEXT_LENGTH: int = int(os.getenv("MAX_CONTEXT_LENGTH", "4000"))
    MIN_RELEVANCE_THRESHOLD: float = float(os.getenv("MIN_RELEVANCE_THRESHOLD", "0.7"))
    
    # Supported file extensions
    CODE_EXTENSIONS: set = {
        '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h', '.hpp',
        '.cs', '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.scala', '.r',
        '.m', '.mm', '.pl', '.sh', '.bash', '.zsh', '.fish', '.ps1', '.bat',
        '.sql', '.html', '.css', '.scss', '.sass', '.less', '.vue', '.svelte',
        '.dart', '.lua', '.vim', '.yaml', '.yml', '.json', '.xml', '.toml',
        '.ini', '.cfg', '.conf', '.dockerfile', '.makefile', '.cmake'
    }
    
    # File patterns to ignore
    IGNORE_PATTERNS: set = {
        'node_modules', '.git', '__pycache__', '.pytest_cache', '.venv', 'venv',
        'env', '.env', 'dist', 'build', '.next', '.nuxt', 'target', 'bin', 'obj',
        '.idea', '.vscode', '.vs', '*.log', '*.tmp', '*.temp', '.DS_Store',
        'Thumbs.db', '*.pyc', '*.pyo', '*.pyd', '.coverage', 'htmlcov'
    }
    
    def validate(self) -> bool:
        """Validate required settings"""
        required_settings = [
            self.SECRET_KEY,
            self.SUPABASE_URL,
            self.SUPABASE_ANON_KEY,
            self.OPENAI_API_KEY,
            self.GEMINI_API_KEY
        ]
        
        return all(setting for setting in required_settings)
    
    def get_file_size_bytes(self) -> int:
        """Convert MAX_FILE_SIZE to bytes"""
        size_str = self.MAX_FILE_SIZE.upper()
        if size_str.endswith('KB'):
            return int(size_str[:-2]) * 1024
        elif size_str.endswith('MB'):
            return int(size_str[:-2]) * 1024 * 1024
        elif size_str.endswith('GB'):
            return int(size_str[:-2]) * 1024 * 1024 * 1024
        else:
            return int(size_str)

# Global settings instance
settings = Settings()
