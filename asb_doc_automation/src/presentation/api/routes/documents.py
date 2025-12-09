"""Document processing endpoints"""
from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from fastapi.responses import FileResponse
from typing import Optional
from pathlib import Path
from datetime import datetime
import shutil
import os
import re

from config.settings import get_settings
from config.dependencies import get_container

router = APIRouter()


@router.post("/process")
async def process_documents(
    boq_file: UploadFile = File(..., description="BOQ Excel/Word file"),
    project_details: UploadFile = File(..., description="Project Details Word file"),
    wir_image: UploadFile = File(..., description="WIR image (PNG/JPG)"),
    ncr_issue: Optional[str] = Form(None),
    ncr_severity: Optional[str] = Form("MEDIUM"),
    rfi_subject: Optional[str] = Form(None),
    rfi_query: Optional[str] = Form(None)
):
    """
    Process all 3 input files and generate 3 documents.
    
    **Standard Workflow:**
    1. Upload BOQ, Project Details, WIR
    2. System validates inputs
    3. Generates Method Statement, NCR, RFI
    4. Returns file paths and status
    """
    settings = get_settings()
    container = get_container()
    logger = container.logger
    
    try:
        # Create temp directory
        temp_dir = settings.temp_dir
        temp_dir.mkdir(exist_ok=True)
        
        # Save uploaded files
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        boq_path = temp_dir / f"boq_{timestamp}_{boq_file.filename}"
        project_path = temp_dir / f"project_{timestamp}_{project_details.filename}"
        wir_path = temp_dir / f"wir_{timestamp}_{wir_image.filename}"
        
        with open(boq_path, "wb") as f:
            shutil.copyfileobj(boq_file.file, f)
        
        with open(project_path, "wb") as f:
            shutil.copyfileobj(project_details.file, f)
        
        with open(wir_path, "wb") as f:
            shutil.copyfileobj(wir_image.file, f)
        
        logger.info(f"Files uploaded: {boq_path.name}, {project_path.name}, {wir_path.name}")
        
        # Get processor service
        processor = container.get_document_processor()
        
        # Process documents
        result = await processor.process(
            boq_file=str(boq_path),
            project_details_file=str(project_path),
            wir_image=str(wir_path),
            ncr_data={"issue": ncr_issue, "severity": ncr_severity} if ncr_issue else None,
            rfi_data={"subject": rfi_subject, "details_of_query": rfi_query} if rfi_subject else None
        )
        
        # Cleanup temp files
        try:
            boq_path.unlink()
            project_path.unlink()
            wir_path.unlink()
        except Exception as e:
            logger.warning(f"Cleanup failed: {e}")
        
        return {
            "success": result["success"],
            "message": result["message"],
            "processing_time": result["processing_time"],
            "output_files": result["output_files"],
            "errors": result["errors"]
        }
        
    except Exception as e:
        logger.error(f"Processing failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/outputs")
async def list_outputs():
    """List all generated documents"""
    settings = get_settings()
    container = get_container()
    
    try:
        files = []
        for file_path in settings.output_dir.glob("*"):
            if file_path.is_file():
                files.append({
                    "filename": file_path.name,
                    "size_bytes": file_path.stat().st_size,
                    "created": datetime.fromtimestamp(file_path.stat().st_ctime).isoformat(),
                    "download_url": f"/api/v1/download/{file_path.name}"
                })
        
        return {
            "count": len(files),
            "files": sorted(files, key=lambda x: x["created"], reverse=True)
        }
        
    except Exception as e:
        container.logger.error(f"Failed to list outputs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{filename}")
async def download_file(filename: str):
    """Download generated document"""
    settings = get_settings()
    
    # Sanitize filename to prevent path traversal
    safe_filename = os.path.basename(filename)
    if not re.match(r'^[a-zA-Z0-9_\-\.]+$', safe_filename):
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    file_path = settings.output_dir / safe_filename
    
    # Ensure the resolved path is within output directory
    try:
        file_path = file_path.resolve()
        output_dir = settings.output_dir.resolve()
        if not str(file_path).startswith(str(output_dir)):
            raise HTTPException(status_code=403, detail="Access denied")
    except (ValueError, OSError):
        raise HTTPException(status_code=400, detail="Invalid file path")
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=str(file_path),
        filename=safe_filename,
        media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    )


@router.delete("/outputs/{filename}")
async def delete_output(filename: str):
    """Delete a generated document"""
    settings = get_settings()
    container = get_container()
    
    # Sanitize filename to prevent path traversal
    safe_filename = os.path.basename(filename)
    if not re.match(r'^[a-zA-Z0-9_\-\.]+$', safe_filename):
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    file_path = settings.output_dir / safe_filename
    
    # Ensure the resolved path is within output directory
    try:
        file_path = file_path.resolve()
        output_dir = settings.output_dir.resolve()
        if not str(file_path).startswith(str(output_dir)):
            raise HTTPException(status_code=403, detail="Access denied")
    except (ValueError, OSError):
        raise HTTPException(status_code=400, detail="Invalid file path")
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        file_path.unlink()
        container.logger.info(f"Deleted file: {filename}")
        return {"message": f"File {filename} deleted successfully"}
    except Exception as e:
        container.logger.error(f"Failed to delete file: {e}")
        raise HTTPException(status_code=500, detail=str(e))
