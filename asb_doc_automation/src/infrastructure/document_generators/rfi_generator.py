"""RFI (Request for Information) document generator."""

from pathlib import Path
from typing import Dict, Any
import structlog

from .base import DocumentGenerator
from config.exceptions import GenerationError


logger = structlog.get_logger(__name__)


class RFIGenerator(DocumentGenerator):
    """Generator for RFI documents."""
    
    def __init__(self):
        self.required_fields = [
            "issue_description"  # Will be used as question if needed
        ]
    
    async def generate(
        self,
        data: Dict[str, Any],
        template_path: Path,
        output_path: Path
    ) -> Path:
        """
        Generate RFI document.
        
        Args:
            data: Extracted data with RFI fields
            template_path: Path to RFI template
            output_path: Output path for generated RFI
            
        Returns:
            Path to generated RFI document
        """
        try:
            logger.info("Generating RFI document", output_path=str(output_path))
            
            # Validate data
            if not self.validate_data(data):
                missing = [f for f in self.required_fields if f not in data]
                raise GenerationError(
                    f"Missing required fields for RFI: {missing}",
                    document_type="RFI"
                )
            
            # Create output directory
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            from datetime import datetime
            from docx import Document
            
            # Auto-generate missing fields
            if not data.get("rfi_number"):
                data["rfi_number"] = f"RFI-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            if not data.get("date"):
                data["date"] = datetime.now().strftime("%Y-%m-%d")
            if not data.get("question"):
                data["question"] = data.get("issue_description", "")
            
            # Try to use template if it exists
            if template_path and template_path.exists():
                doc = Document(str(template_path))
                
                replacements = {
                    "{{rfi_number}}": data.get("rfi_number", ""),
                    "{{date}}": data.get("date", ""),
                    "{{project_name}}": data.get("project_name", ""),
                    "{{project_id}}": data.get("project_id", ""),
                    "{{location}}": data.get("location", ""),
                    "{{contractor}}": data.get("contractor", ""),
                    "{{requestor}}": data.get("requestor", data.get("inspector", "")),
                    "{{question}}": data.get("question", ""),
                    "{{background}}": data.get("background", data.get("issue_description", "")),
                    "{{generated_date}}": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                for paragraph in doc.paragraphs:
                    for key, value in replacements.items():
                        if key in paragraph.text:
                            for run in paragraph.runs:
                                if key in run.text:
                                    run.text = run.text.replace(key, str(value))
                
                for table in doc.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            for paragraph in cell.paragraphs:
                                for key, value in replacements.items():
                                    if key in paragraph.text:
                                        for run in paragraph.runs:
                                            if key in run.text:
                                                run.text = run.text.replace(key, str(value))
                
                if str(output_path).endswith('.txt'):
                    output_path = output_path.with_suffix('.docx')
                
                doc.save(str(output_path))
            else:
                # Create simple RFI document
                doc = Document()
                doc.add_heading('Request for Information (RFI)', 0)
                
                doc.add_heading('RFI Details', level=1)
                doc.add_paragraph(f"RFI Number: {data.get('rfi_number', '')}")
                doc.add_paragraph(f"Date: {data.get('date', '')}")
                doc.add_paragraph(f"Project: {data.get('project_name', 'N/A')}")
                doc.add_paragraph(f"Location: {data.get('location', 'N/A')}")
                doc.add_paragraph(f"Requestor: {data.get('requestor', data.get('inspector', 'N/A'))}")
                
                doc.add_heading('Question/Request', level=1)
                doc.add_paragraph(data.get('question', ''))
                
                doc.add_heading('Background/Context', level=1)
                doc.add_paragraph(data.get('background', data.get('issue_description', '')))
                
                doc.add_heading('Generated Information', level=1)
                doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                doc.add_paragraph("Generated by: ASB Document Automation System")
                
                if str(output_path).endswith('.txt'):
                    output_path = output_path.with_suffix('.docx')
                
                doc.save(str(output_path))
            
            logger.info("RFI document generated successfully", output_path=str(output_path))
            
            return output_path
            
        except Exception as e:
            logger.error("RFI generation failed", error=str(e))
            raise GenerationError(f"Failed to generate RFI: {e}", document_type="RFI")
    
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """Validate RFI data contains required fields."""
        return all(field in data and data[field] for field in self.required_fields)
    
    def get_required_fields(self) -> list[str]:
        """Get required fields for RFI."""
        return self.required_fields
