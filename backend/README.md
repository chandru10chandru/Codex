# Codex Backend

A FastAPI backend for the Codex SaaS application that provides code analysis and natural language query capabilities.

## Features

- **Authentication**: JWT-based user authentication with signup/login
- **File Upload**: Support for zip files and GitHub repository connections
- **Code Analysis**: RAG-based code ingestion and analysis
- **Natural Language Queries**: Ask questions about your codebase in plain English
- **Vector Search**: Semantic search through code embeddings
- **AI Integration**: Powered by OpenAI embeddings and Google Gemini

## Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── routes/                 # API route handlers
│   ├── auth.py            # Authentication routes
│   ├── upload.py          # File upload routes
│   └── query.py           # Query processing routes
├── modules/               # Core business logic
│   ├── rag_ingest.py     # RAG ingestion module
│   ├── rag_query.py      # RAG query processing
│   ├── embeddings.py     # Embedding utilities
│   └── gemini_client.py  # Gemini API client
├── requirements.txt       # Python dependencies
└── env.example           # Environment variables template
```

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Configuration**
   ```bash
   cp env.example .env
   # Edit .env with your actual API keys and configuration
   ```

3. **Required Environment Variables**
   - `SECRET_KEY`: JWT secret key
   - `SUPABASE_URL`: Supabase project URL
   - `SUPABASE_ANON_KEY`: Supabase anonymous key
   - `OPENAI_API_KEY`: OpenAI API key for embeddings
   - `GEMINI_API_KEY`: Google Gemini API key

4. **Database Setup**
   - Set up a Supabase project
   - Create the `codex_code_chunks` table with vector support
   - Configure the `match_code_chunks` function for vector similarity search

5. **Run the Application**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Endpoints

### Authentication
- `POST /auth/signup` - User registration
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user info
- `POST /auth/logout` - User logout

### Upload
- `POST /upload/zip` - Upload zip file
- `POST /upload/github` - Connect GitHub repository
- `GET /upload/status/{upload_id}` - Get upload status
- `DELETE /upload/{upload_id}` - Delete upload

### Query
- `POST /query/` - Process natural language query
- `GET /query/history` - Get query history
- `POST /query/feedback` - Submit feedback
- `GET /query/suggestions` - Get query suggestions

## Database Schema

### codex_code_chunks table
```sql
CREATE TABLE codex_code_chunks (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    embedding VECTOR(1536), -- OpenAI embedding dimension
    metadata JSONB,
    user_id TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create vector similarity search function
CREATE OR REPLACE FUNCTION match_code_chunks(
    query_embedding VECTOR(1536),
    user_id TEXT,
    match_threshold FLOAT DEFAULT 0.7,
    match_count INT DEFAULT 5
)
RETURNS TABLE (
    id INT,
    content TEXT,
    metadata JSONB,
    similarity FLOAT
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        codex_code_chunks.id,
        codex_code_chunks.content,
        codex_code_chunks.metadata,
        1 - (codex_code_chunks.embedding <=> query_embedding) AS similarity
    FROM codex_code_chunks
    WHERE codex_code_chunks.user_id = match_code_chunks.user_id
    AND 1 - (codex_code_chunks.embedding <=> query_embedding) > match_threshold
    ORDER BY codex_code_chunks.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;
```

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
isort .
```

### Type Checking
```bash
mypy .
```

## Deployment

### Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables for Production
- Set `SECRET_KEY` to a secure random string
- Configure `ALLOWED_ORIGINS` for CORS
- Set appropriate `LOG_LEVEL`
- Configure rate limiting as needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License
