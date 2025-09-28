# Teams RAG Bot

Production-ready Microsoft Teams–integrated Retrieval Augmented Generation (RAG) application using FastAPI, LangChain, and pluggable LLM/Embeddings strategy switched entirely via environment variables.

## Features

- **Pluggable LLM Backend**: MODEL_TYPE env switch: `ollama | azure | gemini`
- **Flexible Embeddings**: Override via `EMBED_BACKEND` (sentence_transformers / ollama / azure)
- **Persistent Vector Store**: ChromaDB with configurable directory (`CHROMA_PERSIST_DIR`)
- **Multi-format Ingestion**: CSV, PDF, and raw text ingestion (admin only) with versioning & checksum dedupe
- **RAG Query Endpoint**: Simple RAG query with citations and configurable retrieval
- **Teams Integration**: Bot Framework SDK with identity mapping and role verification
- **Production Ready**: uv for dependency management, proper logging, CORS, health checks

## Quick Start (Development)

### Prerequisites

1. **Install uv** (Python package manager):

   ```powershell
   # Windows (PowerShell)
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   
   # Alternative: pip install uv
   ```

2. **Install Ollama** (if using local LLM):

   ```powershell
   # Download from https://ollama.ai/ or use package manager
   winget install Ollama.Ollama
   
   # Pull required models
   ollama pull llama3.1
   ollama pull mxbai-embed-large
   ```

### Setup and Run

```powershell
# Clone and navigate to project
cd best-bot

# Create virtual environment and install dependencies
uv sync

# Copy environment template and configure
copy .env.example .env
# Edit .env - set MODEL_TYPE and other required values

# Initialize database and seed users
uv run python -m app.scripts.migrate
uv run python -m app.scripts.seed_users

# Start development server (with hot reload)
uv run python scripts/dev.py
```

The API will be available at: <http://localhost:8000>

### API Documentation

- **OpenAPI Docs**: <http://localhost:8000/docs>
- **Health Check**: <http://localhost:8000/health>

## Quick Test

Query the RAG system:

```powershell
# Test query endpoint
curl -X POST "http://localhost:8000/query/" -H "Content-Type: application/json" -d '{\"question\": \"What data is available?\"}'
```

Ingest sample data (admin only - currently uses first seeded user):

```powershell
# Ingest CSV
curl -F "file=@tests/data/sample.csv" -F "source_name=sample_csv" http://localhost:8000/ingest/
```

## Production Deployment

### Using uv (Recommended)

```bash
# Install dependencies
uv sync --no-dev

# Set production environment variables
export MODEL_TYPE=azure  # or ollama/gemini
export LOG_LEVEL=WARNING
export DATABASE_URL=postgresql://...  # for production DB

# Run with production settings
uv run python scripts/prod.py
```

### Using Docker (Coming Soon)

```bash
# Build image
docker build -t teams-rag-bot .

# Run container
docker run -p 8000:8000 --env-file .env teams-rag-bot
```

## Environment Configuration

Core environment variables (see `.env.example` for complete list):

### Required Configuration

```bash
MODEL_TYPE=ollama                    # one of: ollama | azure | gemini
```

### Ollama Configuration (Local Dev)

```bash
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
OLLAMA_EMBED=mxbai-embed-large
```

### Azure OpenAI Configuration (Production)

```bash
AOAI_ENDPOINT=https://your-resource.openai.azure.com/
AOAI_API_KEY=your-api-key
AOAI_DEPLOYMENT_CHAT=gpt-4
AOAI_DEPLOYMENT_EMBED=text-embedding-3-small
```

### Google Gemini Configuration

```bash
GEMINI_API_KEY=your-api-key
GEMINI_MODEL=gemini-1.5-pro
```

## Model Switching

Switch between LLM providers **without code changes** by updating environment variables:

```bash
# Switch to Ollama (local)
echo "MODEL_TYPE=ollama" > .env

# Switch to Azure OpenAI (cloud)
echo "MODEL_TYPE=azure" > .env
echo "AOAI_ENDPOINT=https://..." >> .env
echo "AOAI_API_KEY=..." >> .env

# Restart server - no code changes needed!
```

## Teams Bot Integration

### Development Setup

1. **Create Azure Bot Registration**:
   - Go to Azure Portal > Bot Services
   - Create new Bot Registration
   - Note App ID and generate App Password

2. **Configure Environment**:

   ```bash
   BOT_APP_ID=your-app-id
   BOT_APP_PASSWORD=your-app-password
   BOT_TENANT_ID=your-tenant-id
   ```

3. **Expose Local Server**:

   ```bash
   # Install ngrok or use dev tunnels
   ngrok http 8000
   # Note the https URL: https://abc123.ngrok.io
   ```

4. **Update Bot Registration**:
   - Set messaging endpoint: `https://abc123.ngrok.io/api/messages`

5. **Install in Teams**:
   - Create Teams app manifest
   - Upload to Teams for testing

### Teams Bot Features

- **Natural Language Queries**: Users can ask questions directly in Teams
- **Admin Commands**: Admins can trigger ingestion workflows via Teams
- **Identity Mapping**: Teams user identity mapped to internal user roles
- **Rich Responses**: Formatted answers with source citations

## Architecture

```text
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Teams Client  │    │   FastAPI App    │    │  Vector Store   │
│                 │◄──►│                  │◄──►│   (ChromaDB)    │
│ - Chat Interface│    │ - Auth & Routing │    │ - Embeddings    │
│ - File Upload   │    │ - RAG Pipeline   │    │ - Similarity    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   LLM Backend    │
                       │ ┌──────────────┐ │
                       │ │   Ollama     │ │
                       │ │   Azure AI   │ │
                       │ │   Gemini     │ │
                       │ └──────────────┘ │
                       └──────────────────┘
```

## Development Commands

```powershell
# Development server with hot reload
uv run python scripts/dev.py

# Production server
uv run python scripts/prod.py

# Run tests
uv run pytest

# Database migrations
uv run python -m app.scripts.migrate

# Seed test users
uv run python -m app.scripts.seed_users

# Check dependencies
uv tree

# Update dependencies
uv sync --upgrade
```

## Troubleshooting

### Common Issues

#### 1. "No module named 'app'" Error

- Ensure PYTHONPATH includes `src` directory
- Use the provided scripts: `uv run python scripts/dev.py`

#### 2. ChromaDB Permission Errors

- Check `.chroma` directory permissions
- Delete `.chroma` directory to reset

#### 3. Ollama Connection Failed

- Ensure Ollama is running: `ollama serve`
- Check base URL: `curl http://localhost:11434/api/tags`
- Pull required models: `ollama pull llama3.1`

#### 4. Settings Parsing Error

- Check `.env` file format
- Ensure no spaces around `=` in environment variables
- Use commas without spaces for lists: `item1,item2,item3`

### Logs and Debugging

```powershell
# View logs with structured output
uv run python scripts/dev.py | tee app.log

# Debug specific module
uv run python -c "from app.rag.models import get_model_strategy; print(get_model_strategy())"
```

## Contributing

1. **Setup Development Environment**:

   ```bash
   uv sync
   uv run pre-commit install  # Coming soon
   ```

2. **Run Tests**:

   ```bash
   uv run pytest tests/
   ```

3. **Code Style**:

   ```bash
   uv run black src/
   uv run ruff check src/
   ```

## License

MIT License - see LICENSE file for details.
