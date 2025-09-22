# Codex Full-Stack Integration Guide

This guide will help you set up and run the complete Codex application with both frontend and backend working together.

## 🏗️ Architecture Overview

```
Codex Application
├── Backend (FastAPI) - http://localhost:8000
│   ├── Authentication (JWT)
│   ├── File Upload (ZIP/GitHub)
│   ├── RAG Processing (OpenAI + Gemini)
│   └── Vector Database (Supabase)
└── Frontend (React) - http://localhost:3000
    ├── Modern UI (Tailwind CSS)
    ├── State Management (Zustand)
    ├── File Upload Interface
    └── Query Interface
```

## 🚀 Quick Start

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp env.example .env

# Edit .env with your API keys
# Required: SECRET_KEY, SUPABASE_URL, SUPABASE_ANON_KEY, OPENAI_API_KEY, GEMINI_API_KEY

# Set up database (run in Supabase SQL editor)
# Copy contents of database_setup.sql

# Start backend server
python start.py
```

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
# or use the startup script
node start.js
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔧 Required API Keys

### 1. Supabase Setup
1. Go to [supabase.com](https://supabase.com)
2. Create a new project
3. Get your project URL and anon key from Settings > API
4. Run the SQL commands from `backend/database_setup.sql`

### 2. OpenAI API Key
1. Go to [platform.openai.com](https://platform.openai.com)
2. Create an API key
3. Add credits to your account

### 3. Google Gemini API Key
1. Go to [makersuite.google.com](https://makersuite.google.com)
2. Create an API key for Gemini

## 📁 Project Structure

```
CodeX/
├── backend/                 # FastAPI backend
│   ├── main.py             # Application entry point
│   ├── routes/             # API routes
│   │   ├── auth.py         # Authentication
│   │   ├── upload.py       # File upload
│   │   └── query.py        # Query processing
│   ├── modules/            # Core business logic
│   │   ├── rag_ingest.py   # RAG ingestion
│   │   ├── rag_query.py    # RAG querying
│   │   ├── embeddings.py   # Vector operations
│   │   └── gemini_client.py # AI client
│   ├── requirements.txt    # Python dependencies
│   ├── database_setup.sql  # Database schema
│   └── start.py           # Backend startup script
└── frontend/               # React frontend
    ├── src/
    │   ├── pages/          # Page components
    │   ├── components/     # Reusable components
    │   ├── lib/           # Utilities and API client
    │   └── App.tsx        # Main app component
    ├── package.json       # Node dependencies
    └── start.js          # Frontend startup script
```

## 🔄 Data Flow

### 1. User Authentication
```
Frontend → Backend /auth/login → JWT Token → Frontend Storage
```

### 2. File Upload
```
Frontend → Backend /upload/zip → RAG Processing → Vector Database
```

### 3. Query Processing
```
Frontend → Backend /query → Vector Search → AI Generation → Response
```

## 🧪 Testing the Integration

### 1. Test Authentication
```bash
# Test signup
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","full_name":"Test User"}'

# Test login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'
```

### 2. Test File Upload
```bash
# Test ZIP upload (replace with actual file)
curl -X POST http://localhost:8000/upload/zip \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@test.zip"
```

### 3. Test Query
```bash
# Test query
curl -X POST http://localhost:8000/query/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"What does the main function do?"}'
```

## 🎯 User Journey

### 1. First Time User
1. **Sign Up**: Create account at http://localhost:3000/signup
2. **Upload Code**: Upload ZIP file or connect GitHub repo
3. **Ask Questions**: Use natural language to query codebase
4. **View History**: Check previous queries and uploads

### 2. Returning User
1. **Login**: Sign in with existing credentials
2. **Continue Analysis**: Ask more questions about uploaded code
3. **Upload More**: Add additional codebases
4. **Explore Features**: Use advanced query capabilities

## 🔍 Troubleshooting

### Common Issues

#### Backend Issues
- **Import errors**: Ensure all Python dependencies are installed
- **Database connection**: Verify Supabase URL and key
- **API key errors**: Check OpenAI and Gemini API keys
- **Port conflicts**: Ensure port 8000 is available

#### Frontend Issues
- **Build errors**: Run `npm install` to ensure dependencies are installed
- **API connection**: Verify backend is running on port 8000
- **CORS errors**: Check backend CORS configuration
- **Authentication**: Clear browser storage and try again

#### Integration Issues
- **File upload fails**: Check file size and format
- **Queries timeout**: Verify AI API keys and credits
- **Vector search errors**: Ensure Supabase database is properly set up

### Debug Mode

#### Backend Debug
```bash
# Enable debug logging
export DEBUG=True
python start.py
```

#### Frontend Debug
```bash
# Enable verbose logging
npm run dev -- --debug
```

## 📊 Performance Optimization

### Backend
- **Caching**: Implement Redis for query caching
- **Rate Limiting**: Configure appropriate rate limits
- **Database Indexing**: Optimize Supabase queries
- **Async Processing**: Use background tasks for large uploads

### Frontend
- **Code Splitting**: Implement lazy loading for routes
- **Caching**: Cache API responses
- **Optimistic Updates**: Update UI before API confirmation
- **Bundle Optimization**: Minimize JavaScript bundle size

## 🚀 Production Deployment

### Backend Deployment
1. **Environment**: Set production environment variables
2. **Database**: Use production Supabase instance
3. **Server**: Deploy with Gunicorn or similar WSGI server
4. **Domain**: Configure custom domain and SSL

### Frontend Deployment
1. **Build**: Run `npm run build`
2. **Hosting**: Deploy to Vercel, Netlify, or similar
3. **Environment**: Set production API URL
4. **CDN**: Configure CDN for static assets

## 📈 Monitoring and Analytics

### Backend Monitoring
- **Logs**: Implement structured logging
- **Metrics**: Track API response times and errors
- **Health Checks**: Monitor database and AI service health
- **Alerts**: Set up alerts for critical failures

### Frontend Analytics
- **User Tracking**: Track user interactions
- **Performance**: Monitor page load times
- **Errors**: Track JavaScript errors
- **Usage**: Analyze feature usage patterns

## 🔐 Security Considerations

### Backend Security
- **JWT**: Secure token generation and validation
- **CORS**: Proper CORS configuration
- **Rate Limiting**: Prevent abuse
- **Input Validation**: Validate all inputs
- **API Keys**: Secure storage of API keys

### Frontend Security
- **XSS Protection**: Sanitize user inputs
- **CSRF Protection**: Implement CSRF tokens
- **Secure Storage**: Use secure token storage
- **HTTPS**: Force HTTPS in production

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Tailwind CSS Documentation](https://tailwindcss.com/)
- [Supabase Documentation](https://supabase.com/docs)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Google Gemini Documentation](https://ai.google.dev/docs)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details
