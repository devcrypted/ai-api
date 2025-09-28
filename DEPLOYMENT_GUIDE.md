# Teams RAG Bot - Development & Production Guide

A Teams integration RAG (Retrieval-Augmented Generation) bot built with FastAPI, LangChain, ChromaDB, and Ollama.

## 🚀 Quick Start

### Prerequisites

1. **Python 3.11+**
2. **uv package manager** - Install from [https://docs.astral.sh/uv/](https://docs.astral.sh/uv/)
3. **Ollama** - Install from [https://ollama.ai/](https://ollama.ai/)

### Installation & Setup

```bash
# Clone and enter directory
cd best-bot

# Install dependencies with uv (handles virtual environment automatically)
uv sync

# Install required Ollama models
ollama pull tinyllama
ollama pull mxbai-embed-large

# Initialize database and seed test data
uv run python -m app.cli.seed_db
```

## 🛠️ Development Mode

### Start Development Server

```bash
# Method 1: Using custom dev script (recommended)
python scripts/dev.py

# Method 2: Using uv directly
uv run python scripts/dev.py

# Method 3: Manual uvicorn
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir src
```

**Development server features:**

- 🔄 **Hot reload** - Automatically restarts on code changes
- 📊 **Debug logging** - Detailed logs for development
- 🌐 **CORS enabled** - Allows frontend development
- 📍 **Accessible at:** <http://localhost:8000>
- 📚 **API docs:** <http://localhost:8000/docs>

### Testing Development Setup

```bash
# Test basic endpoints
python test_basic.py

# Test health endpoint only
curl http://localhost:8000/health
```

## 🚀 Production Mode

### Start Production Server

```bash
# Method 1: Using custom prod script (recommended)
python scripts/prod.py

# Method 2: Using uv directly
uv run python scripts/prod.py

# Method 3: Manual uvicorn
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Production server features:**

- ⚡ **Optimized performance** - No reload, minimal logging
- 🔒 **Security focused** - Production-ready CORS settings
- 📈 **Scalable** - Ready for load balancers
- 🛡️ **Error handling** - Graceful error responses

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Model Configuration
MODEL_TYPE=ollama
EMBED_BACKEND=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=tinyllama
OLLAMA_EMBED=mxbai-embed-large

# Database
DATABASE_URL=sqlite+aiosqlite:///./app.db

# Vector Store
CHROMA_PERSIST_DIR=.chroma

# CORS (comma-separated)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# RAG Configuration
RAG_CHUNK_SIZE=1000
RAG_CHUNK_OVERLAP=180

# Logging
LOG_LEVEL=INFO

# Teams Bot (optional)
BOT_APP_ID=your-app-id
BOT_APP_PASSWORD=your-app-password
```

### Model Options

**Ollama Models:**

```bash
# For development (fast, smaller)
ollama pull tinyllama           # 637 MB

# For better quality (slower, larger)
ollama pull llama3.1           # ~4.7 GB
ollama pull deepseek-coder-v2  # 8.9 GB

# Required embedding model
ollama pull mxbai-embed-large   # 669 MB
```

## 📡 API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root endpoint |
| `GET` | `/health` | Health check |
| `POST` | `/query/` | RAG question answering |
| `POST` | `/ingest/` | Document upload & processing |
| `GET` | `/docs` | Interactive API documentation |

### Usage Examples

**Health Check:**

```bash
curl http://localhost:8000/health
# Response: {"status": "ok"}
```

**Query RAG System:**

```bash
curl -X POST "http://localhost:8000/query/" \
  -H "Content-Type: application/json" \
  -d '{"question": "What information do you have available?"}'
```

**Upload Document:**

```bash
curl -X POST "http://localhost:8000/ingest/" \
  -F "file=@document.pdf"
```

## 🗄️ Database Management

### Seed Test Data

```bash
# Create tables and add test users
uv run python -m app.cli.seed_db
```

### Reset Database

```bash
# Remove existing database file
rm app.db
rm -rf .chroma

# Re-create with fresh data
uv run python -m app.cli.seed_db
```

## 🐛 Troubleshooting

### Common Issues

**1. ChromaDB build errors on Windows:**

```bash
# Solution: Install Visual C++ Build Tools or use pre-built wheels
# The project is configured to handle this automatically
```

**2. Ollama connection failed:**

```bash
# Check if Ollama is running
ollama list

# Start Ollama service if needed
ollama serve

# Verify models are available
ollama pull tinyllama
ollama pull mxbai-embed-large
```

**3. Database connection errors:**

```bash
# Reset database
rm app.db
uv run python -m app.cli.seed_db
```

**4. Module import errors:**

```bash
# Ensure proper PYTHONPATH (scripts handle this automatically)
# Or use uv run prefix:
uv run python scripts/dev.py
```

### Debugging Tips

**Enable debug logging:**

```env
LOG_LEVEL=DEBUG
```

**Check server logs:**

- Development logs appear in console
- Look for startup messages and error details

**Test individual components:**

```bash
# Test database connection
uv run python -c "from app.storage.db import init_db; import asyncio; asyncio.run(init_db())"

# Test Ollama connection
curl http://localhost:11434/api/tags
```

## 🏗️ Project Structure

```bash
best-bot/
├── scripts/
│   ├── dev.py          # Development server launcher
│   └── prod.py         # Production server launcher
├── src/
│   └── app/
│       ├── main.py     # FastAPI application
│       ├── settings.py # Configuration management
│       ├── api/        # API endpoints
│       ├── core/       # RAG pipeline & services
│       ├── storage/    # Database & vector store
│       └── cli/        # Command-line utilities
├── pyproject.toml      # Project dependencies & configuration
├── .env               # Environment variables
└── README.md          # This file
```

## 🔄 Development Workflow

1. **Start development:** `python scripts/dev.py`
2. **Make changes** - Hot reload automatically restarts
3. **Test changes:** `python test_basic.py`
4. **Add documents:** Use `/ingest/` endpoint
5. **Test RAG:** Use `/query/` endpoint
6. **Production deploy:** `python scripts/prod.py`

## 📋 Dependencies

- **FastAPI** - Web framework
- **LangChain** - RAG pipeline & LLM integration
- **ChromaDB** - Vector database
- **SQLModel** - Database ORM
- **Ollama** - Local LLM inference
- **uv** - Package & environment management

## 🤝 Contributing

1. Make changes in development mode
2. Test with `python test_basic.py`
3. Update this documentation if needed
4. Test production mode before deployment

---

**🎉 Your Teams RAG Bot is ready!**

Visit <http://localhost:8000/docs> for interactive API documentation.
