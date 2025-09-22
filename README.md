# 🚀 Codex - AI-Powered Code Analysis Platform

Codex is a comprehensive SaaS application that allows developers to upload their code and ask natural language questions about it. Built with modern technologies and powered by AI, Codex provides intelligent insights into codebases through advanced RAG (Retrieval-Augmented Generation) techniques.

## ✨ Features

### 🔐 Authentication
- Secure JWT-based user authentication
- User registration and login
- Protected routes and API endpoints

### 📁 Code Upload
- **ZIP File Upload**: Drag & drop ZIP files containing your code
- **GitHub Integration**: Connect GitHub repositories directly
- **Multi-language Support**: 20+ programming languages supported
- **Smart Processing**: Automatic code parsing and chunking

### 🤖 AI-Powered Analysis
- **Natural Language Queries**: Ask questions in plain English
- **RAG Technology**: Retrieval-Augmented Generation for accurate responses
- **Code Citations**: Get answers with file names and line references
- **Confidence Scoring**: Know how confident the AI is in its answers

### 📊 Advanced Features
- **Vector Search**: Semantic similarity search through your code
- **Query History**: Track and revisit previous questions
- **Upload History**: Monitor your code processing history
- **Real-time Processing**: Fast and efficient code analysis

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend │    │  FastAPI Backend │    │   AI Services   │
│                 │    │                 │    │                 │
│ • Modern UI     │◄──►│ • JWT Auth      │◄──►│ • OpenAI        │
│ • State Mgmt    │    │ • File Upload   │    │ • Google Gemini │
│ • File Upload   │    │ • RAG Processing│    │ • Vector Search │
│ • Query Interface│   │ • API Routes    │    │ • Supabase DB   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+
- API Keys: OpenAI, Google Gemini, Supabase

### 1. Clone the Repository
```bash
git clone <repository-url>
cd CodeX
```

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
cp env.example .env
# Edit .env with your API keys
python start.py
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📋 Detailed Setup

### Backend Configuration

1. **Install Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   ```bash
   cp env.example .env
   ```
   
   Edit `.env` with your API keys:
   ```env
   SECRET_KEY=your-secret-key
   SUPABASE_URL=your-supabase-url
   SUPABASE_ANON_KEY=your-supabase-key
   OPENAI_API_KEY=your-openai-key
   GEMINI_API_KEY=your-gemini-key
   ```

3. **Database Setup**
   - Create a Supabase project
   - Run the SQL commands from `database_setup.sql`
   - Configure vector search functions

4. **Start Backend**
   ```bash
   python start.py
   ```

### Frontend Configuration

1. **Install Dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Start Development Server**
   ```bash
   npm run dev
   ```

## 🧪 Testing

### Run Integration Tests
```bash
python test_integration.py
```

### Manual Testing
1. **Authentication**: Create account and login
2. **Upload**: Upload a ZIP file or connect GitHub repo
3. **Query**: Ask questions about your code
4. **History**: Check your query and upload history

## 📁 Project Structure

```
CodeX/
├── backend/                 # FastAPI backend
│   ├── main.py             # Application entry point
│   ├── routes/             # API routes
│   │   ├── auth.py         # Authentication endpoints
│   │   ├── upload.py       # File upload endpoints
│   │   └── query.py        # Query processing endpoints
│   ├── modules/            # Core business logic
│   │   ├── rag_ingest.py   # RAG ingestion module
│   │   ├── rag_query.py    # RAG query processing
│   │   ├── embeddings.py   # Vector operations
│   │   └── gemini_client.py # AI client
│   ├── requirements.txt    # Python dependencies
│   ├── database_setup.sql  # Database schema
│   └── start.py           # Backend startup script
├── frontend/               # React frontend
│   ├── src/
│   │   ├── pages/          # Page components
│   │   ├── components/     # Reusable components
│   │   ├── lib/           # Utilities and API client
│   │   └── App.tsx        # Main app component
│   ├── package.json       # Node dependencies
│   └── start.js          # Frontend startup script
├── test_integration.py     # Integration tests
├── INTEGRATION_GUIDE.md   # Detailed setup guide
└── README.md              # This file
```

## 🔧 API Endpoints

### Authentication
- `POST /auth/signup` - User registration
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user
- `POST /auth/logout` - User logout

### Upload
- `POST /upload/zip` - Upload ZIP file
- `POST /upload/github` - Connect GitHub repository
- `GET /upload/status/{id}` - Get upload status
- `DELETE /upload/{id}` - Delete upload

### Query
- `POST /query/` - Process natural language query
- `GET /query/history` - Get query history
- `POST /query/feedback` - Submit feedback
- `GET /query/suggestions` - Get query suggestions

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Supabase** - Vector database and authentication
- **OpenAI** - Embeddings and AI processing
- **Google Gemini** - Natural language generation
- **LangChain** - RAG framework
- **JWT** - Authentication tokens

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Styling
- **Zustand** - State management
- **Axios** - HTTP client
- **React Router** - Client-side routing

## 🚀 Deployment

### Backend Deployment
1. Set production environment variables
2. Deploy to cloud platform (AWS, GCP, Azure)
3. Configure production database
4. Set up monitoring and logging

### Frontend Deployment
1. Build production bundle: `npm run build`
2. Deploy to static hosting (Vercel, Netlify)
3. Configure production API URL
4. Set up CDN for optimal performance

## 📊 Performance

- **Fast Processing**: Optimized RAG pipeline
- **Scalable Architecture**: Microservices-ready design
- **Efficient Storage**: Vector database for semantic search
- **Real-time Updates**: WebSocket support for live updates

## 🔐 Security

- **JWT Authentication**: Secure token-based auth
- **Input Validation**: Comprehensive input sanitization
- **CORS Protection**: Proper cross-origin configuration
- **Rate Limiting**: API abuse prevention
- **Secure Storage**: Encrypted sensitive data

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

- **Documentation**: See `INTEGRATION_GUIDE.md` for detailed setup
- **Issues**: Report bugs and feature requests
- **Discussions**: Join community discussions

## 🎯 Roadmap

- [ ] Multi-user collaboration
- [ ] Advanced code metrics
- [ ] Integration with more Git providers
- [ ] Mobile app
- [ ] Enterprise features
- [ ] Plugin system

---

**Built with ❤️ for developers who want to understand their code better.**
