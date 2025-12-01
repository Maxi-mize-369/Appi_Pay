from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from app.config import settings
from app.api.routes import router as api_router
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get the project root directory and frontend directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "aptos_pay")

app = FastAPI(
    title="Aptos Pay API",
    description="Backend for Aptos Pay - Global Payments with Zero Friction",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (CSS, JS, images) from the `aptos_pay` frontend directory
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

# Include API routes
app.include_router(api_router, prefix="/api/v1")

# Serve the main pages
@app.get("/")
async def serve_landing_page():
    return FileResponse(os.path.join(FRONTEND_DIR, "landing_page.html"))

@app.get("/dashboard")
async def serve_dashboard():
    return FileResponse(os.path.join(FRONTEND_DIR, "dashboard.html"))

@app.get("/analytics")
async def serve_analytics():
    return FileResponse(os.path.join(FRONTEND_DIR, "analytics.html"))

@app.get("/ai_mode")
async def serve_ai_mode():
    return FileResponse(os.path.join(FRONTEND_DIR, "ai_mode.html"))

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "aptos-pay-api"}

# Catch-all route for any other frontend routes
@app.get("/{full_path:path}")
async def catch_all(full_path: str):
    # Try to serve the file if it exists
    file_path = os.path.join(FRONTEND_DIR, full_path)
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return FileResponse(file_path)
    
    # Default to landing page for SPA routing
    return FileResponse(os.path.join(FRONTEND_DIR, "landing_page.html"))