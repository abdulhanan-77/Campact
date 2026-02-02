"""
Camp Impact FastAPI application.
All config from env via backend.core.config; no secrets in code.
"""

import sys
from pathlib import Path

# Allow running as "uvicorn main:app --reload" from backend dir (add project root to path)
_backend_dir = Path(__file__).resolve().parent
_project_root = _backend_dir.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Load .env from project root so env vars are available
from dotenv import load_dotenv
load_dotenv(_project_root / ".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.v1.router import api_router
from backend.core.config import settings

app = FastAPI(
    title="Camp Impact API",
    description="Lead generation and outreach engine",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url] if settings.frontend_url else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    """Health check; no credentials exposed."""
    return {"status": "ok"}
