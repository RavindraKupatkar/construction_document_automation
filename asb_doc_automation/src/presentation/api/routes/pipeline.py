"""
Pipeline API Routes - Matches frontend expectations
Handles document generation pipeline requests
"""
from fastapi import APIRouter, File, UploadFile, HTTPException, Form, BackgroundTasks
from fastapi.responses import FileResponse, StreamingResponse
from typing import List, Optional, Dict, Any
import uuid
import asyncio
from pathlib import Path
import structlog
from zipfile import ZipFile
import io
import time
import hashlib

from config.dependencies import get_container

logger = structlog.get_logger()
router = APIRouter()

# In-memory storage for pipeline status (should be moved to database in production)
pipeline_status = {}


def calculate_file_hash(file_content: bytes) -> str:
    """Calculate SHA256 hash of file content"""
    return hashlib.sha256(file_content).hexdigest()


async def process_pipeline_task(
    pipeline_id: str,
    wir_images: List[UploadFile],
    boq_file: Optional[UploadFile],
    project_details: Optional[UploadFile],
    document_type: str
):
    """Background task to process the pipeline"""
    try:
        # Update status to processing
        pipeline_status[pipeline_id]["status"] = "processing"
        pipeline_status[pipeline_id]["current_step"] = "uploading"
        pipeline_status[pipeline_id]["progress"] = 5
        
        container = get_container()
        settings = container.settings
        storage = container.get_storage()
        
        # Save uploaded files temporarily
        input_dir = settings.input_dir
        input_dir.mkdir(parents=True, exist_ok=True)
        
        # Track uploaded files and their hashes
        uploaded_files_info = []
        
        # Save WIR images and calculate hashes (if provided)
        pipeline_status[pipeline_id]["current_step"] = "saving_files"
        wir_paths = []
        wir_hashes = []
        if wir_images:
            for i, wir_image in enumerate(wir_images):
                content = await wir_image.read()
                file_hash = calculate_file_hash(content)
                wir_hashes.append(file_hash)
                
                wir_path = input_dir / f"{pipeline_id}_wir_{i}_{wir_image.filename}"
                with open(wir_path, "wb") as f:
                    f.write(content)
                wir_paths.append(str(wir_path))
                
                # Save file info to database
                await storage.save_pipeline_file(
                    pipeline_id=pipeline_id,
                    file_name=wir_image.filename,
                    file_path=str(wir_path),
                    file_hash=file_hash,
                    file_type="wir_image",
                    file_size=len(content)
                )
                
                uploaded_files_info.append({
                    "name": wir_image.filename,
                    "type": "wir_image",
                    "hash": file_hash,
                    "size": len(content)
                })
        
        pipeline_status[pipeline_id]["progress"] = 15
        
        # Save BOQ file if provided
        boq_path = None
        boq_hash = None
        if boq_file:
            content = await boq_file.read()
            boq_hash = calculate_file_hash(content)
            
            boq_path = input_dir / f"{pipeline_id}_boq_{boq_file.filename}"
            with open(boq_path, "wb") as f:
                f.write(content)
            
            await storage.save_pipeline_file(
                pipeline_id=pipeline_id,
                file_name=boq_file.filename,
                file_path=str(boq_path),
                file_hash=boq_hash,
                file_type="boq",
                file_size=len(content)
            )
            
            uploaded_files_info.append({
                "name": boq_file.filename,
                "type": "boq",
                "hash": boq_hash,
                "size": len(content)
            })
        
        # Save project details if provided
        project_path = None
        project_hash = None
        if project_details:
            content = await project_details.read()
            project_hash = calculate_file_hash(content)
            
            project_path = input_dir / f"{pipeline_id}_project_{project_details.filename}"
            with open(project_path, "wb") as f:
                f.write(content)
            
            await storage.save_pipeline_file(
                pipeline_id=pipeline_id,
                file_name=project_details.filename,
                file_path=str(project_path),
                file_hash=project_hash,
                file_type="project_details",
                file_size=len(content)
            )
            
            uploaded_files_info.append({
                "name": project_details.filename,
                "type": "project_details",
                "hash": project_hash,
                "size": len(content)
            })
        
        pipeline_status[pipeline_id]["uploaded_files"] = uploaded_files_info
        pipeline_status[pipeline_id]["progress"] = 25
        pipeline_status[pipeline_id]["current_step"] = "checking_cache"
        
        # Check cache for WIR extraction
        cached_wir_data = None
        if wir_hashes and wir_hashes[0]:
            cached_wir = await storage.get_extraction_cache(wir_hashes[0], "wir_ocr")
            if cached_wir:
                logger.info("Using cached WIR extraction", file_hash=wir_hashes[0])
                cached_wir_data = cached_wir["extracted_data"]
                pipeline_status[pipeline_id]["cache_hit"] = True
                pipeline_status[pipeline_id]["cached_extraction"] = {
                    "file_name": cached_wir["file_name"],
                    "cached_at": cached_wir["created_at"]
                }
        
        pipeline_status[pipeline_id]["progress"] = 30
        pipeline_status[pipeline_id]["current_step"] = "ocr_extracting"
        
        # Process documents
        service = container.get_document_processor()
        
        # Use first WIR image for now (can be enhanced to handle multiple)
        result = await service.process(
            boq_file=str(boq_path) if boq_path else None,
            project_details_file=str(project_path) if project_path else None,
            wir_image=wir_paths[0] if wir_paths else None,
            document_type=document_type,
            cached_wir_data=cached_wir_data  # Pass cached data if available
        )
        
        pipeline_status[pipeline_id]["progress"] = 80
        pipeline_status[pipeline_id]["current_step"] = "saving_extraction_results"
        
        # Save extraction results to cache (if not already cached)
        try:
            if result.get("wir_data") and wir_hashes and wir_hashes[0] and not cached_wir_data:
                cache_id = await storage.save_extraction_cache(
                    file_hash=wir_hashes[0],
                    file_name=wir_images[0].filename if wir_images else "wir_image",
                    file_type="image",
                    extraction_type="wir_ocr",
                    extracted_data=result["wir_data"],
                    pipeline_id=pipeline_id
                )
                
                # Link extraction to pipeline
                await storage.save_extraction_result(
                    pipeline_id=pipeline_id,
                    extraction_cache_id=cache_id,
                    document_type=document_type,
                    result_data={
                        "extraction_type": "wir_ocr",
                        "file_hash": wir_hashes[0],
                        "success": True
                    }
                )
                
                logger.info("WIR extraction cached", file_hash=wir_hashes[0], cache_id=cache_id)
        except Exception as cache_error:
            logger.warning("Failed to cache extraction", error=str(cache_error))
            # Continue even if caching fails
        
        pipeline_status[pipeline_id]["progress"] = 90
        pipeline_status[pipeline_id]["current_step"] = "finalizing_docx"
        
        logger.info("Setting status to complete", pipeline_id=pipeline_id, success=result.get("success"))
        
        if result["success"]:
            # Store output files
            pipeline_status[pipeline_id]["status"] = "complete"
            pipeline_status[pipeline_id]["progress"] = 100
            pipeline_status[pipeline_id]["current_step"] = "complete"
            pipeline_status[pipeline_id]["documents"] = []
            
            # Calculate quality score (simplified)
            quality_score = 85
            pipeline_status[pipeline_id]["quality_score"] = quality_score
            
            for doc_type, doc_path in result["output_files"].items():
                doc_path_obj = Path(doc_path)
                if doc_path_obj.exists():
                    file_size = doc_path_obj.stat().st_size
                    
                    pipeline_status[pipeline_id]["documents"].append({
                        "type": doc_type,
                        "filename": doc_path_obj.name,
                        "path": str(doc_path_obj),
                        "size": file_size
                    })
                    
                    # Save to database
                    try:
                        await storage.save_generated_document(
                            pipeline_id=pipeline_id,
                            document_type=doc_type,
                            file_name=doc_path_obj.name,
                            file_path=str(doc_path_obj),
                            file_size=file_size,
                            quality_score=quality_score
                        )
                    except Exception as save_error:
                        logger.warning("Failed to save document to database", error=str(save_error))
            
            logger.info("Pipeline completed successfully", pipeline_id=pipeline_id, doc_count=len(pipeline_status[pipeline_id]["documents"]))
            
        else:
            pipeline_status[pipeline_id]["status"] = "error"
            pipeline_status[pipeline_id]["error"] = result.get("errors", ["Processing failed"])
            logger.error("Pipeline failed", pipeline_id=pipeline_id, errors=result.get("errors"))
        
        pipeline_status[pipeline_id]["completed_at"] = time.time()
        
    except Exception as e:
        logger.error("Pipeline processing failed", error=str(e), pipeline_id=pipeline_id)
        pipeline_status[pipeline_id]["status"] = "error"
        pipeline_status[pipeline_id]["error"] = str(e)


@router.post("/run-pipeline")
async def run_pipeline(
    background_tasks: BackgroundTasks,
    document_type: str = Form("NCR"),
    wir_images: List[UploadFile] = File(default=[]),
    boq_file: Optional[UploadFile] = File(None),
    project_details: Optional[UploadFile] = File(None)
):
    """
    Start a new document generation pipeline
    
    - **wir_images**: Work Inspection Request images (required for NCR/RFI, optional for METHOD_STATEMENT)
    - **boq_file**: Bill of Quantities file (optional)
    - **project_details**: Project details document (optional)
    - **document_type**: Type of document to generate (NCR, METHOD_STATEMENT, RFI)
    """
    try:
        # Validate inputs based on document type
        if document_type == "METHOD_STATEMENT":
            # For method statement, require at least BOQ or project details
            if not boq_file and not project_details:
                raise HTTPException(
                    status_code=422,
                    detail="Method Statement requires at least BOQ file or project details"
                )
        else:
            # For NCR/RFI, require WIR images
            if len(wir_images) == 0:
                raise HTTPException(
                    status_code=422,
                    detail=f"{document_type} requires at least one WIR image"
                )
        
        # Generate unique pipeline ID
        pipeline_id = str(uuid.uuid4())
        
        # Initialize pipeline status
        pipeline_status[pipeline_id] = {
            "pipeline_id": pipeline_id,
            "status": "queued",
            "current_step": "uploading",
            "progress": 0,
            "document_type": document_type,
            "created_at": time.time(),
            "estimated_time_remaining": 60,  # seconds
            "documents": [],
            "error": None
        }
        
        # Start background processing
        background_tasks.add_task(
            process_pipeline_task,
            pipeline_id,
            wir_images,
            boq_file,
            project_details,
            document_type
        )
        
        logger.info("Pipeline started", pipeline_id=pipeline_id, document_type=document_type)
        
        return {
            "success": True,
            "pipeline_id": pipeline_id,
            "message": "Pipeline started successfully"
        }
        
    except Exception as e:
        logger.error("Failed to start pipeline", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{pipeline_id}")
async def get_pipeline_status(pipeline_id: str):
    """
    Get the current status of a pipeline
    
    - **pipeline_id**: Unique pipeline identifier
    """
    if pipeline_id not in pipeline_status:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    status = pipeline_status[pipeline_id]
    
    # Calculate estimated time remaining based on progress
    if status["status"] == "processing":
        elapsed = time.time() - status["created_at"]
        if status["progress"] > 0:
            estimated_total = elapsed / (status["progress"] / 100)
            estimated_remaining = max(0, estimated_total - elapsed)
            status["estimated_time_remaining"] = int(estimated_remaining)
    
    return status


@router.get("/download/{pipeline_id}/{doc_type}")
async def download_document(pipeline_id: str, doc_type: str):
    """
    Download a specific document from a completed pipeline
    
    - **pipeline_id**: Unique pipeline identifier
    - **doc_type**: Document type to download
    """
    if pipeline_id not in pipeline_status:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    status = pipeline_status[pipeline_id]
    
    if status["status"] != "complete":
        raise HTTPException(status_code=400, detail="Pipeline not complete")
    
    # Find the document
    document = None
    for doc in status["documents"]:
        if doc["type"].lower() == doc_type.lower():
            document = doc
            break
    
    if not document:
        raise HTTPException(status_code=404, detail=f"Document type '{doc_type}' not found")
    
    file_path = Path(document["path"])
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on server")
    
    return FileResponse(
        path=str(file_path),
        filename=document["filename"],
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@router.get("/download/{pipeline_id}/all")
async def download_all_documents(pipeline_id: str):
    """
    Download all documents from a pipeline as a ZIP file
    
    - **pipeline_id**: Unique pipeline identifier
    """
    if pipeline_id not in pipeline_status:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    status = pipeline_status[pipeline_id]
    
    if status["status"] != "complete":
        raise HTTPException(status_code=400, detail="Pipeline not complete")
    
    if not status["documents"]:
        raise HTTPException(status_code=404, detail="No documents available")
    
    # Create ZIP file in memory
    zip_buffer = io.BytesIO()
    
    with ZipFile(zip_buffer, 'w') as zip_file:
        for doc in status["documents"]:
            file_path = Path(doc["path"])
            if file_path.exists():
                zip_file.write(file_path, arcname=doc["filename"])
    
    zip_buffer.seek(0)
    
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename=documents_{pipeline_id}.zip"}
    )


@router.get("/pipelines/list")
async def list_pipelines(limit: int = 100):
    """
    List all pipelines with their file information
    
    - **limit**: Maximum number of pipelines to return (default: 100)
    """
    try:
        container = get_container()
        storage = container.get_storage()
        
        pipelines = await storage.list_all_pipelines(limit=limit)
        
        return {
            "success": True,
            "pipelines": pipelines,
            "count": len(pipelines)
        }
        
    except Exception as e:
        logger.error("Failed to list pipelines", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipelines/{pipeline_id}/files")
async def get_pipeline_files(pipeline_id: str):
    """
    Get all files uploaded for a specific pipeline
    
    - **pipeline_id**: Unique pipeline identifier
    """
    try:
        container = get_container()
        storage = container.get_storage()
        
        files = await storage.get_pipeline_files(pipeline_id)
        
        return {
            "success": True,
            "pipeline_id": pipeline_id,
            "files": files,
            "count": len(files)
        }
        
    except Exception as e:
        logger.error("Failed to get pipeline files", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipelines/{pipeline_id}/extractions")
async def get_pipeline_extractions(pipeline_id: str):
    """
    Get all extraction results for a specific pipeline
    
    - **pipeline_id**: Unique pipeline identifier
    """
    try:
        container = get_container()
        storage = container.get_storage()
        
        extractions = await storage.get_pipeline_extractions(pipeline_id)
        
        return {
            "success": True,
            "pipeline_id": pipeline_id,
            "extractions": extractions,
            "count": len(extractions)
        }
        
    except Exception as e:
        logger.error("Failed to get pipeline extractions", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipelines/{pipeline_id}/documents")
async def get_pipeline_documents(pipeline_id: str):
    """
    Get all generated documents for a specific pipeline
    
    - **pipeline_id**: Unique pipeline identifier
    """
    try:
        container = get_container()
        storage = container.get_storage()
        
        documents = await storage.get_pipeline_documents(pipeline_id)
        
        return {
            "success": True,
            "pipeline_id": pipeline_id,
            "documents": documents,
            "count": len(documents)
        }
        
    except Exception as e:
        logger.error("Failed to get pipeline documents", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cache/extraction/{file_hash}")
async def get_cached_extraction(file_hash: str, extraction_type: str = "wir_ocr"):
    """
    Get cached extraction result by file hash
    
    - **file_hash**: SHA256 hash of the file
    - **extraction_type**: Type of extraction (wir_ocr, boq_parse, project_parse)
    """
    try:
        container = get_container()
        storage = container.get_storage()
        
        cached = await storage.get_extraction_cache(file_hash, extraction_type)
        
        if not cached:
            raise HTTPException(status_code=404, detail="Cached extraction not found")
        
        return {
            "success": True,
            "cached": True,
            "data": cached
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get cached extraction", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
