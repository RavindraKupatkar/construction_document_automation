"""
Static file serving for frontend
Serves the upload.html page and handles CORS
"""
from fastapi import APIRouter
from fastapi.responses import FileResponse
from pathlib import Path

router = APIRouter()

# Get frontend directory
FRONTEND_DIR = Path(__file__).parent.parent.parent.parent.parent / "frontend"


@router.get("/")
async def serve_frontend():
    """Serve the main upload page"""
    html_file = FRONTEND_DIR / "upload.html"
    if html_file.exists():
        return FileResponse(str(html_file))
    return {"error": "Frontend not found"}


@router.get("/upload")
async def serve_upload_page():
    """Alternative route for upload page"""
    html_file = FRONTEND_DIR / "upload.html"
    if html_file.exists():
        return FileResponse(str(html_file))
    return {"error": "Frontend not found"}
