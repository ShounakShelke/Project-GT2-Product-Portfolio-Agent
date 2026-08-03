# RUN_DEMO_SCRIPT.md

**Path:** `docs\RUN_DEMO_SCRIPT.md`

# Project Profolio - Demo Script & Run Guide

## 📋 Overview
This document provides a comprehensive guide to running, testing, and building Project Profolio, including error resolution steps.

---

## 🚨 Critical Issues Identified

### Issue 1: Missing API Router (backend/app/api.py)
**Severity:** CRITICAL
**Impact:** Backend will fail to start - FastAPI requires routes to be defined

**Error Details:**
- File `backend/app/api.py` exists but is **EMPTY** (0 bytes)
- This causes: `ModuleNotFoundError: No module named 'app.api.routes'` in `backend/app/main.py`

**Solution:** Create the missing API router file

---

## 🔧 Step-by-Step Resolution

### Step 1: Fix the Empty API File

```bash
# Create the missing API router file
cat > backend/app/api.py << 'EOF'
"""API Router Module - Main entry point for all API routes"""

from fastapi import APIRouter

# Create main router
router = APIRouter(prefix="/api", tags=["API"])

# Import and include all route modules
from app.api.routes import router as routes_router

router.include_router(routes_router)

# Health check endpoint
@router.get("/health")
async def health_check():
    return {"status": "healthy", "message": "DRAF API is running"}

# Version endpoint
@router.get("/version")
async def get_version():
    return {"version": "0.1.0", "service": "DRAF API"}
EOF

echo "✅ Created backend/app/api.py with basic router structure"
```

---

### Step 2: Create API Routes Module

```bash
# Create the routes directory and __init__.py
mkdir -p backend/app/api

# Create __init__.py to make it a Python package
cat > backend/app/api/__init__.py << 'EOF'
"""API Routes Package"""
from . import routes  # noqa
EOF

# Create routes.py with example endpoints
cat > backend/app/api/routes.py << 'EOF'
"""Main API Routes - Define all your API endpoints here"""

from fastapi import APIRouter, Depends
from app.core.config import get_settings, Settings

router = APIRouter()

@router.get("/settings")
async def get_application_settings(settings: Settings = Depends(get_settings)):
    """Get application settings"""
    return {
        "app_name": settings.app_name,
        "environment": settings.environment,
        "database_url": settings.effective_database_url,
        "frontend_origin": settings.frontend_origin
    }

@router.get("/config")
async def get_config():
    """Get basic configuration"""
    return {
        "service": "DRAF API",
        "status": "operational",
        "endpoints": ["/api/health", "/api/version", "/api/settings", "/api/config"]
    }
EOF

echo "✅ Created backend/app/api/routes.py with example endpoints"
```

---

### Step 3: Install Dependencies

```bash
# Install Node.js dependencies (frontend)
echo "📦 Installing Node.js dependencies..."
cd frontend && npm install && cd ..

# Install Python dependencies (backend)
echo "📦 Installing Python dependencies..."
cd backend && uv sync --frozen && cd ..

echo "✅ All dependencies installed"
```

---

### Step 4: Environment Configuration

```bash
# Copy example .env file if it doesn't exist
if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    echo "⚠️  Created backend/.env from example"
fi

# Check required environment variables
echo "📋 Required environment variables:"
echo "  - OPENAI_API_KEY (for LLM operations)"
echo "  - NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD (for graph database)"
echo "  - QDRANT_URL (for vector database)"
echo "  - FRONTEND_ORIGIN (for CORS configuration)"

# Set default values for development
cat > backend/.env << 'EOF'
# Development Environment Configuration
APP_NAME=DRAF API
ENVIRONMENT=development

# Database Configuration
DATABASE_URL=sqlite+aiosqlite:///./draf_local.db
SQLITE_FALLBACK_URL=sqlite+aiosqlite:///./draf_local.db
QDRANT_URL=http://localhost:6333

# Neo4j Configuration (optional for development)
NEO4J_URI=None
NEO4J_USERNAME=None
NEO4J_PASSWORD=None
NEO4J_DATABASE=neo4j

# API Keys (required for full functionality)
OPENAI_API_KEY=your-openai-api-key-here
TAVILY_API_KEY=your-tavily-api-key-here
FIRECRAWL_API_KEY=your-firecrawl-api-key-here
GEMINI_API_KEY=your-gemini-api-key-here
GROQ_API_KEY=your-groq-api-key-here

# Frontend Origin for CORS
FRONTEND_ORIGIN=http://127.0.0.1:5173

# Application Settings
SEARCH_PRIMARY_PROVIDER=tavily
LLM_PRIMARY_PROVIDER=gemini
GEMINI_MODEL=gemini-2.0-flash
GROQ_MODEL=llama-3.3-70b-versatile
EOF

echo "✅ Created backend/.env with development configuration"
```

---

### Step 5: Run Development Server

```bash
# Method 1: Using npm scripts (recommended)
echo "🚀 Starting development servers..."
npm run dev

# Method 2: Manual startup (alternative)
# Terminal 1: Backend
# cd backend && uv run uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
# cd frontend && npm run dev
```

**Expected Output:**
- Backend: `Application startup complete - http://localhost:8000`
- Frontend: `Vite dev server running at http://localhost:5173`

---

### Step 6: Test Backend Services

```bash
# Test backend health
echo "🧪 Testing backend health..."
curl -s http://localhost:8000/api/health | jq .

# Test backend version
echo "🧪 Testing backend version..."
curl -s http://localhost:8000/api/version | jq .

# Test backend settings
echo "🧪 Testing backend settings..."
curl -s http://localhost:8000/api/settings | jq .

# Test backend config
echo "🧪 Testing backend config..."
curl -s http://localhost:8000/api/config | jq .
```

**Expected Response:**
```json
{"status":"healthy","message":"DRAF API is running"}
{"version":"0.1.0","service":"DRAF API"}
```

---

### Step 7: Build for Production

```bash
# Clean previous builds
echo "🧹 Cleaning previous builds..."
npm run clean

# Build frontend
echo "🏗️  Building frontend..."
npm run build:frontend

# Build backend (if needed)
echo "🏗️  Building backend..."
cd backend && uv run python -m build && cd ..

echo "✅ Build completed successfully"
```

**Build Output Location:**
- Frontend: `frontend/dist/`
- Backend: `backend/dist/`

---

### Step 8: Run Tests

```bash
# Run frontend tests
echo "🧪 Running frontend tests..."
cd frontend && npm run test && cd ..

# Run backend tests
echo "🧪 Running backend tests..."
cd backend && uv run pytest -v && cd ..

# Run all tests
echo "🧪 Running all tests..."
npm test
```

**Test Coverage:**
- Frontend: React component tests
- Backend: Pytest async tests
- Integration: End-to-end tests

---

### Step 9: Verify All Components

```bash
# Check backend structure
echo "📋 Verifying backend structure..."
ls -la backend/app/
ls -la backend/app/api/

# Check frontend structure
echo "📋 Verifying frontend structure..."
ls -la frontend/src/routes/
ls -la frontend/src/components/

# Verify package.json scripts
echo "📋 Available npm scripts:"
npm run | grep -E '^  ' | sed 's/^  //'
```

---

## 📊 Common Issues & Solutions

### Issue: Backend fails to start
**Error:** `ModuleNotFoundError: No module named 'app.api.routes'`

**Solution:**
```bash
# Ensure api.py exists and has content
ls -la backend/app/api.py
wc -l backend/app/api.py

# If empty, recreate it
rm backend/app/api.py
cat > backend/app/api.py << 'EOF'
from fastapi import APIRouter
router = APIRouter(prefix="/api", tags=["API"])
from app.api.routes import router as routes_router
router.include_router(routes_router)
@router.get("/health")
async def health_check():
    return {"status": "healthy"}
EOF
```

---

### Issue: Missing Python dependencies
**Error:** `ModuleNotFoundError` for any Python package

**Solution:**
```bash
cd backend
uv pip install -r requirements.txt
cd ..
```

---

### Issue: Frontend build fails
**Error:** React/TypeScript compilation errors

**Solution:**
```bash
cd frontend
npm install
npm run build
cd ..
```

---

### Issue: Database connection problems
**Error:** Connection refused to database services

**Solution:**
```bash
# Ensure databases are running
# For SQLite: File-based, no server needed
# For Qdrant: docker run -p 6333:6333 qdrant/qdrant
# For Neo4j: docker run -p 7687:7687 -p 7474:7474 neo4j:latest
```

---

## 🎯 Demo Script

### Quick Start Demo (5 minutes)

```bash
#!/bin/bash
# Demo script for Project Profolio

echo "🚀 Project Profolio - Quick Start Demo"
echo "================================="

# Step 1: Setup
echo "📦 Setting up Project Profolio..."
npm run install:all

# Step 2: Start services
echo "🚀 Starting development servers..."
npm run dev &

# Wait for services to start
sleep 10

# Step 3: Test endpoints
echo "🧪 Testing API endpoints..."
echo ""

echo "Backend Health Check:"
curl -s http://localhost:8000/api/health | jq .

echo ""
echo "Backend Version:"
curl -s http://localhost:8000/api/version | jq .

echo ""
echo "Backend Settings:"
curl -s http://localhost:8000/api/settings | jq .

# Step 4: Run tests
echo ""
echo "🧪 Running tests..."
npm test

# Step 5: Build
echo ""
echo "🏗️  Building for production..."
npm run build

echo ""
echo "✅ Demo completed successfully!"
echo "📊 Summary:"
echo "  - Backend: http://localhost:8000"
echo "  - Frontend: http://localhost:5173"
echo "  - API Docs: http://localhost:8000/docs"
```

---

## 📚 Additional Commands

### Start Backend Only
```bash
cd backend && uv run uvicorn app.main:app --reload --port 8000
```

### Start Frontend Only
```bash
cd frontend && npm run dev
```

### Run Backend Tests Only
```bash
cd backend && uv run pytest -v
```

### Run Frontend Tests Only
```bash
cd frontend && npm run test
```

### Lint Code
```bash
# Frontend
cd frontend && npm run lint

# Backend
cd backend && uv run ruff check .
```

### Clean Project
```bash
npm run clean
```

---

## 🔍 Troubleshooting Guide

### Problem: Port already in use
**Solution:** Change port in `backend/app/main.py`:
```python
app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
```

### Problem: CORS errors
**Solution:** Update `FRONTEND_ORIGIN` in `backend/.env`:
```env
FRONTEND_ORIGIN=http://localhost:5173
```

### Problem: Missing API keys
**Solution:** Get API keys from respective providers and update `.env`:
- OpenAI: https://platform.openai.com/api-keys
- Tavily: https://app.tavily.com
- Firecrawl: https://firecrawl.dev
- Gemini: https://aistudio.google.com
- Groq: https://console.groq.com

### Problem: Database connection issues
**Solution:** Check database URLs in `backend/app/core/config.py`:
```python
database_url: str = "sqlite+aiosqlite:///./draf_local.db"
```

---

## 📈 Success Metrics

After completing all steps, verify:

✅ Backend starts without errors
✅ Frontend compiles successfully
✅ API endpoints respond correctly
✅ Tests pass without failures
✅ Build completes without warnings
✅ All services are accessible

---

## 📝 Notes

- **Development Mode:** Uses `--reload` flag for auto-restart on code changes
- **Production Mode:** Remove `--reload` flag for stable operation
- **Environment:** Always use `.env` file for configuration (never commit API keys)
- **Dependencies:** Use `uv` for Python package management (faster than pip)
- **Testing:** Run tests before commits to ensure code quality

---

## 🎉 Congratulations!

You've successfully set up Project Profolio. The system is now ready for development, testing, and production deployment.

**Next Steps:**
1. Add your actual API keys to `backend/.env`
2. Implement your business logic in the API routes
3. Add frontend components and pages
4. Write comprehensive tests
5. Deploy to your target environment

For questions or issues, refer to the project documentation in the `docs/` directory.