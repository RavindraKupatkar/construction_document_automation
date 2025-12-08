"""
Document Processing Service - Application Layer
Use case: Process construction documents (BOQ, Project Details, WIR) → Generate outputs
Follows Single Responsibility Principle: Only orchestrates the workflow
"""
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime
import logging

from config.settings import Settings


class DocumentProcessingService:
    """
    Main application service for document processing.
    Orchestrates the complete workflow following SOLID principles.
    """
    
    def __init__(
        self,
        settings: Settings,
        logger: logging.Logger,
        ocr_service,
        llm_service,
        storage_service=None
    ):
        """
        Dependency Injection: All dependencies passed in
        Makes testing easier and follows Dependency Inversion Principle
        """
        self.settings = settings
        self.logger = logger
        self.ocr_service = ocr_service
        self.llm_service = llm_service
        self.storage_service = storage_service
    
    async def process(
        self,
        boq_file: Optional[str] = None,
        project_details_file: Optional[str] = None,
        wir_image: Optional[str] = None,
        ncr_data: Optional[Dict] = None,
        rfi_data: Optional[Dict] = None,
        document_type: str = "ALL",
        cached_wir_data: Optional[Dict] = None
    ) -> Dict:
        """
        Main processing workflow - generates specific document type
        
        Args:
            boq_file: Path to BOQ file (required for METHOD_STATEMENT)
            project_details_file: Path to project details (required for METHOD_STATEMENT)
            wir_image: Path to WIR image (required for NCR and RFI)
            ncr_data: Optional NCR scenario data
            rfi_data: Optional RFI scenario data
            document_type: Type of document to generate (NCR, RFI, METHOD_STATEMENT, or ALL)
            
        Returns:
            Dict with success status, output files, errors, processing time
        """
        start_time = datetime.now()
        errors = []
        output_files = {}
        
        self.logger.info("=" * 60)
        self.logger.info("STARTING DOCUMENT PROCESSING")
        self.logger.info("=" * 60)
        
        try:
            # Step 1: Validate inputs
            self.logger.info("Step 1/6: Validating inputs...")
            is_valid, validation_errors = self._validate_inputs(
                boq_file, project_details_file, wir_image, document_type
            )
            
            if not is_valid:
                return {
                    "success": False,
                    "message": "Input validation failed",
                    "output_files": {},
                    "errors": validation_errors,
                    "processing_time": 0.0
                }
            
            self.logger.info("✓ Inputs validated")
            
            # Parse inputs based on document type
            boq_data = {}
            project_data = {}
            wir_data = {}
            
            # Parse BOQ if provided (for METHOD_STATEMENT or if provided for other types)
            if boq_file:
                self.logger.info("Step 2: Parsing BOQ...")
                boq_data = await self._parse_boq(boq_file)
                self.logger.info(f"✓ Parsed {len(boq_data.get('items', []))} BOQ items")
            
            # Parse project details if provided (for any document type)
            if project_details_file:
                self.logger.info("Step 3: Parsing Project Details...")
                project_data = await self._parse_project_details(project_details_file)
                self.logger.info(f"✓ Parsed project: {project_data.get('project_name', 'Unknown')}")
            
            # NCR and RFI: Need WIR image
            if document_type in ["NCR", "RFI", "ALL"]:
                if cached_wir_data:
                    self.logger.info("Step 4: Using cached WIR data...")
                    wir_data = cached_wir_data
                    self.logger.info(f"✓ Using cached WIR extraction (skipped OCR)")
                elif wir_image:
                    self.logger.info("Step 4: Extracting WIR data...")
                    wir_data = await self._extract_wir(wir_image)
                    if wir_data:
                        self.logger.info(f"✓ Extracted WIR data")
                    else:
                        self.logger.warning("⚠️ WIR extraction failed or no data found")
            
            # Generate only the requested document type
            if document_type == "METHOD_STATEMENT" or document_type == "ALL":
                self.logger.info("Step 5: Generating Method Statement...")
                ms_path = await self._generate_method_statement(boq_data, project_data, boq_file, project_details_file)
                if ms_path:
                    output_files["method_statement"] = ms_path
                    self.logger.info(f"✓ Method Statement: {ms_path}")
                else:
                    errors.append("Method Statement generation failed")
            
            if document_type == "NCR" or document_type == "ALL":
                self.logger.info("Step 6: Generating NCR...")
                ncr_path = await self._generate_ncr(project_data, ncr_data, wir_data)
                if ncr_path:
                    output_files["ncr"] = ncr_path
                    self.logger.info(f"✓ NCR: {ncr_path}")
                else:
                    errors.append("NCR generation failed")
            
            if document_type == "RFI" or document_type == "ALL":
                self.logger.info("Step 7: Generating RFI...")
                rfi_path = await self._generate_rfi(project_data, rfi_data, wir_data)
                if rfi_path:
                    output_files["rfi"] = rfi_path
                    self.logger.info(f"✓ RFI: {rfi_path}")
                else:
                    errors.append("RFI generation failed")
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Success if at least one document was generated
            success = len(output_files) > 0
            message = f"✅ Generated {len(output_files)} document(s) successfully!" if success else "⚠️ Document generation failed"
            
            self.logger.info("=" * 60)
            self.logger.info(message)
            self.logger.info(f"Processing time: {processing_time:.2f}s")
            self.logger.info("=" * 60)
            
            return {
                "success": success,
                "message": message,
                "output_files": output_files,
                "errors": errors,
                "processing_time": processing_time,
                "wir_data": wir_data if 'wir_data' in locals() else None  # Include for caching
            }
            
        except Exception as e:
            self.logger.error(f"Processing failed: {str(e)}", exc_info=True)
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "success": False,
                "message": f"Processing failed: {str(e)}",
                "output_files": output_files,
                "errors": [str(e)] + errors,
                "processing_time": processing_time
            }
    
    def _validate_inputs(
        self, 
        boq_file: Optional[str], 
        project_file: Optional[str], 
        wir_file: Optional[str],
        document_type: str = "NCR"
    ) -> tuple[bool, list]:
        """Validate input files exist and have correct extensions"""
        errors = []
        
        # BOQ file is optional
        if boq_file:
            boq_path = Path(boq_file)
            if not boq_path.exists():
                errors.append(f"BOQ file not found: {boq_file}")
            elif boq_path.suffix not in self.settings.allowed_boq_extensions:
                errors.append(f"Invalid BOQ file type: {boq_path.suffix}")
        
        # Project file is optional
        if project_file:
            project_path = Path(project_file)
            if not project_path.exists():
                errors.append(f"Project file not found: {project_file}")
            elif project_path.suffix not in self.settings.allowed_project_extensions:
                errors.append(f"Invalid project file type: {project_path.suffix}")
        
        # WIR file validation depends on document type
        if document_type == "METHOD_STATEMENT":
            # For method statement, WIR is optional but at least BOQ or project details required
            if not boq_file and not project_file:
                errors.append("Method Statement requires at least BOQ file or project details")
        else:
            # For NCR/RFI, WIR file is required
            if not wir_file:
                errors.append(f"{document_type} requires WIR image")
            else:
                wir_path = Path(wir_file)
                if not wir_path.exists():
                    errors.append(f"WIR image not found: {wir_file}")
                elif wir_path.suffix.lower() not in self.settings.allowed_wir_extensions:
                    errors.append(f"Invalid WIR file type: {wir_path.suffix}")
        
        # If WIR is provided (even for METHOD_STATEMENT), validate it
        if wir_file and document_type == "METHOD_STATEMENT":
            wir_path = Path(wir_file)
            if not wir_path.exists():
                errors.append(f"WIR image not found: {wir_file}")
            elif wir_path.suffix.lower() not in self.settings.allowed_wir_extensions:
                errors.append(f"Invalid WIR file type: {wir_path.suffix}")
        
        return len(errors) == 0, errors
    
    async def _parse_boq(self, boq_file: str) -> Dict:
        """Parse BOQ file"""
        try:
            from src.parsers.boq_parser import BOQParser
            parser = BOQParser(boq_file)
            return parser.parse()
        except Exception as e:
            self.logger.error(f"BOQ parsing failed: {e}")
            raise
    
    async def _parse_project_details(self, project_file: str) -> Dict:
        """Parse project details file"""
        try:
            from src.parsers.project_details_parser import ProjectDetailsParser
            parser = ProjectDetailsParser(project_file)
            return parser.parse()
        except Exception as e:
            self.logger.error(f"Project details parsing failed: {e}")
            raise
    
    async def _extract_wir(self, wir_image: str) -> Optional[Dict]:
        """Extract consultant's response from WIR image using OCR"""
        try:
            from pathlib import Path
            
            wir_path = Path(wir_image)
            if not wir_path.exists():
                self.logger.warning(f"WIR image not found: {wir_image}")
                return None
            
            # Use OCR service if available
            if self.ocr_service is None:
                self.logger.warning("OCR service not available, using placeholder WIR data")
                return {"consultant_response": "Consultant's response extracted from WIR image"}
            
            # Perform OCR on the WIR image
            ocr_result = await self.ocr_service.extract_text(wir_path)
            # OCR service returns dict with "text" key
            ocr_text = ocr_result.get("text", "") if isinstance(ocr_result, dict) else str(ocr_result)
            
            if not ocr_text:
                self.logger.warning("No text extracted from WIR image")
                return None
            
            self.logger.info(f"OCR extracted {len(ocr_text)} characters from WIR")
            
            # Extract consultant's response section
            # Look for "CONSULTANTS COMMENTS" or similar section header
            lines = ocr_text.split('\n')
            response_lines = []
            found_section = False
            
            for i, line in enumerate(lines):
                line_clean = line.strip().upper()
                
                # Look for consultant comments section header
                if "CONSULTANT" in line_clean and ("COMMENT" in line_clean or "RESPONSE" in line_clean):
                    found_section = True
                    # Extract lines after the header until we hit another section or end markers
                    end_markers = [
                        "THE CONSULTANT'S COMMENTS SHALL NOT RELIEVE",
                        "CONTRACTOR OF ANY",
                        "RESPONSIBILITIES UNDER THE CONTRACT",
                        "SIGNATURE",
                        "APPROVED BY"
                    ]
                    
                    # Labels to skip (not part of actual response)
                    skip_labels = ["date:", "section a", "section b", "section c", "section d"]
                    
                    # Start from next line after header
                    for j in range(i + 1, len(lines)):
                        current_line = lines[j].strip()
                        current_lower = current_line.lower()
                        
                        # Stop if we hit an end marker
                        if any(marker in lines[j].upper() for marker in end_markers):
                            break
                        
                        # Stop if we hit "Consultant:" label (signature line)
                        if current_lower.startswith("consultant:") and len(current_line) < 20:
                            break
                        
                        # Skip labels and section markers
                        if any(current_lower.startswith(label) or current_lower == label for label in skip_labels):
                            continue
                        
                        # Skip standalone dates (format: DD/MM/YYYY)
                        if len(current_line) <= 12 and current_line.count('/') == 2:
                            continue
                        
                        # Include non-empty lines that are actual content
                        if current_line and len(current_line) > 2:
                            response_lines.append(current_line)
                    
                    break
            
            if response_lines:
                response_text = '\n'.join(response_lines)
            else:
                response_text = "No consultant response found in WIR"
            
            return {
                "consultant_response": response_text.strip() if response_text else "Response extracted from WIR",
                "full_text": ocr_text
            }
            
        except Exception as e:
            self.logger.error(f"WIR extraction failed: {e}")
            return None
    
    async def _generate_method_statement(self, boq_data: Dict, project_data: Dict, boq_file: str = None, project_file: str = None) -> Optional[str]:
        """Generate Method Statement using template"""
        try:
            from src.infrastructure.document_generators.placeholder_template_filler import PlaceholderTemplateFiller
            from pathlib import Path
            
            # Use template from input folder
            template_path = Path("input") / "Test 3. Method Statement MS.docx"
            
            if not template_path.exists():
                self.logger.error(f"Template not found: {template_path}")
                return None
            
            # Prepare data for template
            items = boq_data.get('items', [])
            scope_text = "\n".join([f"• {item.get('description', 'N/A')}" for item in items[:10]])
            
            template_data = {
                "project_name": project_data.get("project_name", "N/A"),
                "location": project_data.get("location", "N/A"),
                "client": project_data.get("client", "N/A"),
                "contractor": project_data.get("contractor", "ASB Contracting"),
                "main_contractor": project_data.get("contractor", "ASB Contracting"),
                "date": datetime.now().strftime("%Y-%m-%d"),
                "rev_no": "00",
                "rev": "00",
                "issued_by": "Site Engineer - ASB",
                "checked_by": "Project Manager",
                "signature": "________________________",
                "supervision_consultant_review": "Approved",
                "scope": scope_text,
                "description": f"Construction works covering {len(items)} activities",
                "contents": "\\n".join([f"{i+1}. {item.get('description', 'N/A')[:50]}" for i, item in enumerate(items[:5])]),
                "prepared_by": "Site Engineer - ASB"
            }
            
            # Fill template
            output_filename = f"Method_Statement_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
            output_path = self.settings.output_dir / output_filename
            
            filler = PlaceholderTemplateFiller(str(template_path))
            success = filler.fill_template(template_data, str(output_path))
            
            return str(output_path) if success else None
            
        except Exception as e:
            self.logger.error(f"Method Statement generation failed: {e}")
            return None
    
    async def _generate_ncr(self, project_data: Dict, ncr_data: Optional[Dict], wir_data: Optional[Dict] = None) -> Optional[str]:
        """Generate NCR document using template"""
        try:
            from src.infrastructure.document_generators.placeholder_template_filler import PlaceholderTemplateFiller
            from pathlib import Path
            
            # Use template from input folder
            template_path = Path("input") / "Test 7. Non-Conformance Report (NCR).docx"
            
            if not template_path.exists():
                self.logger.error(f"NCR template not found: {template_path}")
                self.logger.error("Please provide a valid NCR template in the input folder")
                return None
            
            # Default scenario if not provided
            if ncr_data is None or not ncr_data.get("issue"):
                ncr_data = {
                    "issue": "Cold joint observed at slab edge",
                    "severity": "HIGH"
                }
            
            template_data = {
                "project_name": project_data.get("project_name", "N/A"),
                "project": project_data.get("project_name", "N/A"),
                "location": project_data.get("location", "N/A"),
                "contractor": project_data.get("contractor", "ASB Contracting"),
                "issued_to": project_data.get("contractor", "Site Team"),
                "copy_to": "QA/QC Department",
                "subject": ncr_data.get("issue", "Quality Non-Conformance"),
                "ref_no": f"NCR-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                "ncr_ref": f"NCR-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                "date": datetime.now().strftime("%Y-%m-%d"),
                "date_of_issue": datetime.now().strftime("%Y-%m-%d"),
                "person_responsible": "Site Engineer",
                "cost_impact": "To be assessed",
                "description": ncr_data.get("issue", "Quality issue observed"),
                "corrective_action": "Rectification as per approved method and specifications",
                "identified_by": "QC Inspector",
                "department": "Quality Control",
                "proposed_by": "Site Engineer - ASB",
                "prepared_by": "Site Engineer - ASB",
                "checked_by": "Quality Engineer",
                "verified_by": "QA Manager",
                "reviewed_by": "Project Manager",
                "rev": "00"
            }
            
            # Fill template
            output_filename = f"NCR_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
            output_path = self.settings.output_dir / output_filename
            
            filler = PlaceholderTemplateFiller(str(template_path))
            success = filler.fill_template(template_data, str(output_path))
            
            if not success:
                self.logger.error("NCR template is corrupted or invalid. Please provide a valid .docx template.")
                return None
            
            return str(output_path)
            
        except Exception as e:
            self.logger.error(f"NCR generation failed: {e}")
            self.logger.error("Template may be corrupted. Please check 'input/Test 7. Non-Conformance Report (NCR).docx'")
            return None
    
    async def _generate_rfi(self, project_data: Dict, rfi_data: Optional[Dict], wir_data: Optional[Dict] = None) -> Optional[str]:
        """Generate RFI document using template"""
        try:
            from src.infrastructure.document_generators.placeholder_template_filler import PlaceholderTemplateFiller
            from pathlib import Path
            
            # Use template from input folder
            template_path = Path("input") / "Test 1 . Request for Information RFI.docx"
            
            if not template_path.exists():
                self.logger.error(f"Template not found: {template_path}")
                return None
            
            # Default scenario if not provided
            if rfi_data is None or not rfi_data.get("subject"):
                rfi_data = {
                    "subject": "Request for Clarification - Missing Dimension",
                    "details_of_query": "Dimension not specified in drawing. Please provide clarification."
                }
            
            template_data = {
                "project_name": project_data.get("project_name", "N/A"),
                "location": project_data.get("location", "N/A"),
                "contractor": project_data.get("contractor", "ASB Contracting"),
                "ref_no": f"RFI-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                "date": datetime.now().strftime("%Y-%m-%d"),
                "rfi_subject": rfi_data.get("subject", "Request for Information"),
                "subject": rfi_data.get("subject", "Request for Information"),
                "reference_document": "As per approved drawings and specifications",
                "trades": "General Construction",
                "trades / discipline": "General Construction",
                "details": rfi_data.get("details_of_query", "Please provide information"),
                "details_of_query": rfi_data.get("details_of_query", "Please provide information"),
                "details of rfi": rfi_data.get("details_of_query", "Please provide information"),
                "prepared_by": "Site Engineer - ASB",
                "checked_by": "Project Manager",
                "received_by": "Consultant Office",
                "rev": "00",
                "rev.": "00",
                "po_no": project_data.get("po_number", "N/A"),
                "attached_documents": "Refer to attached drawings",
                # Response fields - using underscore format for consistency
                # Use WIR data if available, otherwise use default
                "consultants_response": wir_data.get("consultant_response", "Awaiting consultant's response") if wir_data else "Awaiting consultant's response",
                "contractor_response": "To be updated upon receipt",
                "contractor's response": "To be updated upon receipt",
                "mp_engineer_rep": "Pending review",
                "engineer_rep": "Pending review",
                "mp project manager": "Pending approval",
                "project_manager": "Pending approval",
                "client_approval": "Pending",
                "client approval.": "Pending"
            }
            
            # Fill template
            output_filename = f"RFI_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
            output_path = self.settings.output_dir / output_filename
            
            filler = PlaceholderTemplateFiller(str(template_path))
            success = filler.fill_template(template_data, str(output_path))
            
            return str(output_path) if success else None
            
        except Exception as e:
            self.logger.error(f"RFI generation failed: {e}")
            return None
