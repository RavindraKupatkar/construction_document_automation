"""SQLite storage implementation."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import structlog

from .base import StorageProvider
from config.exceptions import StorageError
from config.settings import get_settings


logger = structlog.get_logger(__name__)


class SQLiteStorage(StorageProvider):
    """SQLite-based storage for workflow state."""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize SQLite storage.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.settings = get_settings()
        self.db_path = db_path or self.settings.database_url.replace("sqlite:///", "")
        
        # Ensure parent directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self._init_database()
        logger.info("SQLite storage initialized", db_path=self.db_path)
    
    def _init_database(self) -> None:
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS workflows (
                    workflow_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    user_id TEXT,
                    state TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # Create extraction_cache table for storing OCR/extraction results
            conn.execute("""
                CREATE TABLE IF NOT EXISTS extraction_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_hash TEXT NOT NULL UNIQUE,
                    file_name TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    extraction_type TEXT NOT NULL,
                    extracted_data TEXT NOT NULL,
                    pipeline_id TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # Create pipeline_files table for tracking uploaded files per pipeline
            conn.execute("""
                CREATE TABLE IF NOT EXISTS pipeline_files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pipeline_id TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_hash TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    upload_date TEXT NOT NULL
                )
            """)
            
            # Create extraction_results table for linking pipelines to extractions
            conn.execute("""
                CREATE TABLE IF NOT EXISTS extraction_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pipeline_id TEXT NOT NULL,
                    extraction_cache_id INTEGER NOT NULL,
                    document_type TEXT NOT NULL,
                    result_data TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (extraction_cache_id) REFERENCES extraction_cache(id)
                )
            """)
            
            # Create generated_documents table for storing output documents
            conn.execute("""
                CREATE TABLE IF NOT EXISTS generated_documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pipeline_id TEXT NOT NULL,
                    document_type TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    quality_score REAL,
                    generated_at TEXT NOT NULL
                )
            """)
            
            # Create indexes
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_workflows_status 
                ON workflows(status)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_workflows_user_id 
                ON workflows(user_id)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_extraction_cache_hash 
                ON extraction_cache(file_hash)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_pipeline_files_pipeline_id 
                ON pipeline_files(pipeline_id)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_extraction_results_pipeline_id 
                ON extraction_results(pipeline_id)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_generated_documents_pipeline_id 
                ON generated_documents(pipeline_id)
            """)
            
            conn.commit()
    
    async def save_workflow(self, workflow_id: str, state: Dict[str, Any]) -> None:
        """
        Save workflow state to database.
        
        Args:
            workflow_id: Workflow identifier
            state: Workflow state dictionary
        """
        try:
            now = datetime.now().isoformat()
            state_json = json.dumps(state)
            
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO workflows (workflow_id, status, user_id, state, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    workflow_id,
                    state.get("status", "pending"),
                    state.get("user_id"),
                    state_json,
                    now,
                    now
                ))
                conn.commit()
            
            logger.info("Workflow saved", workflow_id=workflow_id)
            
        except sqlite3.IntegrityError:
            # Workflow already exists, update instead
            await self.update_workflow(workflow_id, state)
        except Exception as e:
            logger.error("Failed to save workflow", workflow_id=workflow_id, error=str(e))
            raise StorageError(f"Failed to save workflow: {e}")
    
    async def get_workflow(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve workflow state from database.
        
        Args:
            workflow_id: Workflow identifier
            
        Returns:
            Workflow state or None if not found
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT state FROM workflows WHERE workflow_id = ?
                """, (workflow_id,))
                
                row = cursor.fetchone()
                
                if row:
                    state = json.loads(row["state"])
                    logger.info("Workflow retrieved", workflow_id=workflow_id)
                    return state
                else:
                    logger.warning("Workflow not found", workflow_id=workflow_id)
                    return None
                    
        except Exception as e:
            logger.error("Failed to retrieve workflow", workflow_id=workflow_id, error=str(e))
            raise StorageError(f"Failed to retrieve workflow: {e}")
    
    async def update_workflow(self, workflow_id: str, updates: Dict[str, Any]) -> None:
        """
        Update workflow state in database.
        
        Args:
            workflow_id: Workflow identifier
            updates: Updates to apply to state
        """
        try:
            # Get existing state
            existing_state = await self.get_workflow(workflow_id)
            
            if not existing_state:
                raise StorageError(f"Workflow not found: {workflow_id}")
            
            # Merge updates
            existing_state.update(updates)
            
            # Save back
            now = datetime.now().isoformat()
            state_json = json.dumps(existing_state)
            
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    UPDATE workflows 
                    SET status = ?, state = ?, updated_at = ?
                    WHERE workflow_id = ?
                """, (
                    existing_state.get("status", "pending"),
                    state_json,
                    now,
                    workflow_id
                ))
                conn.commit()
            
            logger.info("Workflow updated", workflow_id=workflow_id)
            
        except Exception as e:
            logger.error("Failed to update workflow", workflow_id=workflow_id, error=str(e))
            raise StorageError(f"Failed to update workflow: {e}")
    
    async def list_workflows(
        self,
        status: Optional[str] = None,
        user_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        List workflows with optional filters.
        
        Args:
            status: Filter by status
            user_id: Filter by user_id
            limit: Maximum number of workflows to return
            
        Returns:
            List of workflow states
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                query = "SELECT state FROM workflows WHERE 1=1"
                params = []
                
                if status:
                    query += " AND status = ?"
                    params.append(status)
                
                if user_id:
                    query += " AND user_id = ?"
                    params.append(user_id)
                
                query += " ORDER BY updated_at DESC LIMIT ?"
                params.append(limit)
                
                cursor = conn.execute(query, params)
                
                workflows = []
                for row in cursor.fetchall():
                    workflows.append(json.loads(row["state"]))
                
                logger.info("Workflows listed", count=len(workflows), status=status, user_id=user_id)
                
                return workflows
                
        except Exception as e:
            logger.error("Failed to list workflows", error=str(e))
            raise StorageError(f"Failed to list workflows: {e}")
    
    async def delete_workflow(self, workflow_id: str) -> None:
        """
        Delete workflow from database.
        
        Args:
            workflow_id: Workflow identifier
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM workflows WHERE workflow_id = ?", (workflow_id,))
                conn.commit()
            
            logger.info("Workflow deleted", workflow_id=workflow_id)
            
        except Exception as e:
            logger.error("Failed to delete workflow", workflow_id=workflow_id, error=str(e))
            raise StorageError(f"Failed to delete workflow: {e}")
    
    async def save_extraction_cache(
        self,
        file_hash: str,
        file_name: str,
        file_type: str,
        extraction_type: str,
        extracted_data: Dict[str, Any],
        pipeline_id: Optional[str] = None
    ) -> int:
        """
        Save extraction result to cache.
        
        Args:
            file_hash: SHA256 hash of the file
            file_name: Original file name
            file_type: Type of file (image, pdf, excel, etc.)
            extraction_type: Type of extraction (wir_ocr, boq_parse, project_parse)
            extracted_data: Extracted data dictionary
            pipeline_id: Optional pipeline ID
            
        Returns:
            Cache ID
        """
        try:
            now = datetime.now().isoformat()
            data_json = json.dumps(extracted_data)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT OR REPLACE INTO extraction_cache 
                    (file_hash, file_name, file_type, extraction_type, extracted_data, pipeline_id, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (file_hash, file_name, file_type, extraction_type, data_json, pipeline_id, now, now))
                conn.commit()
                cache_id = cursor.lastrowid
            
            logger.info("Extraction cached", file_hash=file_hash, cache_id=cache_id)
            return cache_id
            
        except Exception as e:
            logger.error("Failed to save extraction cache", error=str(e))
            raise StorageError(f"Failed to save extraction cache: {e}")
    
    async def get_extraction_cache(self, file_hash: str, extraction_type: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached extraction result by file hash.
        
        Args:
            file_hash: SHA256 hash of the file
            extraction_type: Type of extraction
            
        Returns:
            Cached extraction data or None
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT * FROM extraction_cache 
                    WHERE file_hash = ? AND extraction_type = ?
                    ORDER BY updated_at DESC
                    LIMIT 1
                """, (file_hash, extraction_type))
                
                row = cursor.fetchone()
                
                if row:
                    return {
                        "id": row["id"],
                        "file_hash": row["file_hash"],
                        "file_name": row["file_name"],
                        "file_type": row["file_type"],
                        "extraction_type": row["extraction_type"],
                        "extracted_data": json.loads(row["extracted_data"]),
                        "pipeline_id": row["pipeline_id"],
                        "created_at": row["created_at"],
                        "updated_at": row["updated_at"]
                    }
                return None
                
        except Exception as e:
            logger.error("Failed to get extraction cache", error=str(e))
            raise StorageError(f"Failed to get extraction cache: {e}")
    
    async def save_pipeline_file(
        self,
        pipeline_id: str,
        file_name: str,
        file_path: str,
        file_hash: str,
        file_type: str,
        file_size: int
    ) -> int:
        """
        Save uploaded file information.
        
        Args:
            pipeline_id: Pipeline identifier
            file_name: Original file name
            file_path: Path where file is stored
            file_hash: SHA256 hash of the file
            file_type: Type of file
            file_size: File size in bytes
            
        Returns:
            File record ID
        """
        try:
            now = datetime.now().isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT INTO pipeline_files 
                    (pipeline_id, file_name, file_path, file_hash, file_type, file_size, upload_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (pipeline_id, file_name, file_path, file_hash, file_type, file_size, now))
                conn.commit()
                file_id = cursor.lastrowid
            
            logger.info("Pipeline file saved", pipeline_id=pipeline_id, file_id=file_id)
            return file_id
            
        except Exception as e:
            logger.error("Failed to save pipeline file", error=str(e))
            raise StorageError(f"Failed to save pipeline file: {e}")
    
    async def get_pipeline_files(self, pipeline_id: str) -> List[Dict[str, Any]]:
        """
        Get all files for a pipeline.
        
        Args:
            pipeline_id: Pipeline identifier
            
        Returns:
            List of file records
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT * FROM pipeline_files WHERE pipeline_id = ?
                    ORDER BY upload_date DESC
                """, (pipeline_id,))
                
                files = []
                for row in cursor.fetchall():
                    files.append({
                        "id": row["id"],
                        "pipeline_id": row["pipeline_id"],
                        "file_name": row["file_name"],
                        "file_path": row["file_path"],
                        "file_hash": row["file_hash"],
                        "file_type": row["file_type"],
                        "file_size": row["file_size"],
                        "upload_date": row["upload_date"]
                    })
                
                return files
                
        except Exception as e:
            logger.error("Failed to get pipeline files", error=str(e))
            raise StorageError(f"Failed to get pipeline files: {e}")
    
    async def save_extraction_result(
        self,
        pipeline_id: str,
        extraction_cache_id: int,
        document_type: str,
        result_data: Dict[str, Any]
    ) -> int:
        """
        Save extraction result linked to pipeline.
        
        Args:
            pipeline_id: Pipeline identifier
            extraction_cache_id: ID from extraction_cache table
            document_type: Type of document being generated
            result_data: Result data dictionary
            
        Returns:
            Result record ID
        """
        try:
            now = datetime.now().isoformat()
            data_json = json.dumps(result_data)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT INTO extraction_results 
                    (pipeline_id, extraction_cache_id, document_type, result_data, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (pipeline_id, extraction_cache_id, document_type, data_json, now))
                conn.commit()
                result_id = cursor.lastrowid
            
            logger.info("Extraction result saved", pipeline_id=pipeline_id, result_id=result_id)
            return result_id
            
        except Exception as e:
            logger.error("Failed to save extraction result", error=str(e))
            raise StorageError(f"Failed to save extraction result: {e}")
    
    async def get_pipeline_extractions(self, pipeline_id: str) -> List[Dict[str, Any]]:
        """
        Get all extraction results for a pipeline.
        
        Args:
            pipeline_id: Pipeline identifier
            
        Returns:
            List of extraction results with cached data
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT er.*, ec.file_name, ec.file_type, ec.extraction_type, ec.extracted_data
                    FROM extraction_results er
                    JOIN extraction_cache ec ON er.extraction_cache_id = ec.id
                    WHERE er.pipeline_id = ?
                    ORDER BY er.created_at DESC
                """, (pipeline_id,))
                
                results = []
                for row in cursor.fetchall():
                    results.append({
                        "id": row["id"],
                        "pipeline_id": row["pipeline_id"],
                        "extraction_cache_id": row["extraction_cache_id"],
                        "document_type": row["document_type"],
                        "result_data": json.loads(row["result_data"]),
                        "created_at": row["created_at"],
                        "file_name": row["file_name"],
                        "file_type": row["file_type"],
                        "extraction_type": row["extraction_type"],
                        "extracted_data": json.loads(row["extracted_data"])
                    })
                
                return results
                
        except Exception as e:
            logger.error("Failed to get pipeline extractions", error=str(e))
            raise StorageError(f"Failed to get pipeline extractions: {e}")
    
    async def list_all_pipelines(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        List all pipelines with their file counts.
        
        Args:
            limit: Maximum number of pipelines to return
            
        Returns:
            List of pipeline summaries
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT 
                        pf.pipeline_id,
                        COUNT(DISTINCT pf.id) as file_count,
                        MAX(pf.upload_date) as last_upload,
                        GROUP_CONCAT(DISTINCT pf.file_type) as file_types
                    FROM pipeline_files pf
                    GROUP BY pf.pipeline_id
                    ORDER BY last_upload DESC
                    LIMIT ?
                """, (limit,))
                
                pipelines = []
                for row in cursor.fetchall():
                    pipelines.append({
                        "pipeline_id": row["pipeline_id"],
                        "file_count": row["file_count"],
                        "last_upload": row["last_upload"],
                        "file_types": row["file_types"].split(",") if row["file_types"] else []
                    })
                
                return pipelines
                
        except Exception as e:
            logger.error("Failed to list pipelines", error=str(e))
            raise StorageError(f"Failed to list pipelines: {e}")
    
    async def save_generated_document(
        self,
        pipeline_id: str,
        document_type: str,
        file_name: str,
        file_path: str,
        file_size: int,
        quality_score: Optional[float] = None
    ) -> int:
        """
        Save generated document information.
        
        Args:
            pipeline_id: Pipeline identifier
            document_type: Type of document (NCR, RFI, METHOD_STATEMENT)
            file_name: Generated file name
            file_path: Path where file is stored
            file_size: File size in bytes
            quality_score: Optional quality score
            
        Returns:
            Document record ID
        """
        try:
            now = datetime.now().isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT INTO generated_documents 
                    (pipeline_id, document_type, file_name, file_path, file_size, quality_score, generated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (pipeline_id, document_type, file_name, file_path, file_size, quality_score, now))
                conn.commit()
                doc_id = cursor.lastrowid
            
            logger.info("Generated document saved", pipeline_id=pipeline_id, doc_id=doc_id)
            return doc_id
            
        except Exception as e:
            logger.error("Failed to save generated document", error=str(e))
            raise StorageError(f"Failed to save generated document: {e}")
    
    async def get_pipeline_documents(self, pipeline_id: str) -> List[Dict[str, Any]]:
        """
        Get all generated documents for a pipeline.
        
        Args:
            pipeline_id: Pipeline identifier
            
        Returns:
            List of generated document records
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT * FROM generated_documents WHERE pipeline_id = ?
                    ORDER BY generated_at DESC
                """, (pipeline_id,))
                
                documents = []
                for row in cursor.fetchall():
                    documents.append({
                        "id": row["id"],
                        "pipeline_id": row["pipeline_id"],
                        "document_type": row["document_type"],
                        "file_name": row["file_name"],
                        "file_path": row["file_path"],
                        "file_size": row["file_size"],
                        "quality_score": row["quality_score"],
                        "generated_at": row["generated_at"]
                    })
                
                return documents
                
        except Exception as e:
            logger.error("Failed to get pipeline documents", error=str(e))
            raise StorageError(f"Failed to get pipeline documents: {e}")


def get_storage_provider() -> StorageProvider:
    """Get default storage provider instance."""
    return SQLiteStorage()
