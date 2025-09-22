# Codex Backend Setup Guide

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   ```bash
   cp env.example .env
   # Edit .env with your API keys
   ```

3. **Set up Database**
   - Create a Supabase project
   - Run the SQL commands from `database_setup.sql` in your Supabase SQL editor

4. **Start the Server**
   ```bash
   python start.py
   ```

## Required API Keys

You need to obtain the following API keys:

### 1. Supabase
- Go to [supabase.com](https://supabase.com)
- Create a new project
- Get your project URL and anon key from Settings > API

### 2. OpenAI
- Go to [platform.openai.com](https://platform.openai.com)
- Create an API key
- Add credits to your account

### 3. Google Gemini
- Go to [makersuite.google.com](https://makersuite.google.com)
- Create an API key for Gemini

## Environment Variables

Create a `.env` file with:

```env
SECRET_KEY=your-secret-key-change-in-production
SUPABASE_URL=your-supabase-url
SUPABASE_ANON_KEY=your-supabase-anon-key
OPENAI_API_KEY=your-openai-api-key
GEMINI_API_KEY=your-gemini-api-key
```

## Database Setup

1. In your Supabase project, go to the SQL Editor
2. Copy and paste the contents of `database_setup.sql`
3. Run the SQL commands to create the necessary tables and functions

## Testing the API

1. Start the server: `python start.py`
2. Run the test script: `python test_api.py`
3. Visit http://localhost:8000/docs for interactive API documentation

## API Endpoints

### Authentication
- `POST /auth/signup` - Register a new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user info

### Upload
- `POST /upload/zip` - Upload zip file
- `POST /upload/github` - Connect GitHub repository

### Query
- `POST /query/` - Ask questions about your code

## Troubleshooting

### Common Issues

1. **Import errors**: Make sure all dependencies are installed
2. **Database connection**: Verify Supabase URL and key
3. **API key errors**: Check that all API keys are valid
4. **File upload issues**: Ensure upload directory exists

### Getting Help

- Check the logs for error messages
- Verify all environment variables are set
- Test individual components using the test script

## Production Deployment

1. Set `DEBUG=False` in environment
2. Use a secure `SECRET_KEY`
3. Configure proper CORS origins
4. Set up proper logging
5. Use a production WSGI server like Gunicorn

## Features

- ✅ JWT Authentication
- ✅ File Upload (ZIP)
- ✅ GitHub Repository Integration
- ✅ RAG-based Code Analysis
- ✅ Natural Language Queries
- ✅ Vector Similarity Search
- ✅ AI-powered Code Explanations
- ✅ Citation-linked Responses
