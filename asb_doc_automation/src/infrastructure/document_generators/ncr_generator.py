"""NCR (Non-Conformance Report) document generator."""

from pathlib import Path
from typing import Dict, Any
import structlog

from .base import DocumentGenerator
from config.exceptions import GenerationError


logger = structlog.get_logger(__name__)


class NCRGenerator(DocumentGenerator):
    """Generator for NCR documents."""
    
    def __init__(self):
        self.required_fields = [
            "issue_description"  # Only truly required field
        ]
    
    async def generate(
        self,
        data: Dict[str, Any],
        template_path: Path,
        output_path: Path
    ) -> Path:
        """
        Generate NCR document.
        
        Args:
            data: Extracted data with NCR fields
            template_path: Path to NCR template
            output_path: Output path for generated NCR
            
        Returns:
            Path to generated NCR document
        """
        try:
            logger.info("Generating NCR document", output_path=str(output_path))
            
            # Validate data
            if not self.validate_data(data):
                missing = [f for f in self.required_fields if f not in data]
                raise GenerationError(
                    f"Missing required fields for NCR: {missing}",
                    document_type="NCR"
                )
            
            # Create output directory
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Generate document (template or simple)
            from datetime import datetime
            from docx import Document
            
            # Auto-generate missing fields
            if not data.get("ncr_number"):
                data["ncr_number"] = f"NCR-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            if not data.get("date"):
                data["date"] = datetime.now().strftime("%Y-%m-%d")
            if not data.get("severity"):
                data["severity"] = "Medium"
            
            # Try to use template if it exists
            if template_path and template_path.exists():
                doc = Document(str(template_path))
                
                # Replace placeholders
                replacements = {
                    "{{ncr_number}}": data.get("ncr_number", ""),
                    "{{date}}": data.get("date", ""),
                    "{{project_name}}": data.get("project_name", ""),
                    "{{project_id}}": data.get("project_id", ""),
                    "{{location}}": data.get("location", ""),
                    "{{contractor}}": data.get("contractor", ""),
                    "{{inspector}}": data.get("inspector", ""),
                    "{{issue_description}}": data.get("issue_description", ""),
                    "{{severity}}": data.get("severity", ""),
                    "{{corrective_actions}}": data.get("corrective_actions", ""),
                    "{{generated_date}}": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                # Replace in paragraphs
                for paragraph in doc.paragraphs:
                    for key, value in replacements.items():
                        if key in paragraph.text:
                            for run in paragraph.runs:
                                if key in run.text:
                                    run.text = run.text.replace(key, str(value))
                
                # Replace in tables
                for table in doc.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            for paragraph in cell.paragraphs:
                                for key, value in replacements.items():
                                    if key in paragraph.text:
                                        for run in paragraph.runs:
                                            if key in run.text:
                                                run.text = run.text.replace(key, str(value))
                
                # Change extension to .docx if needed
                if str(output_path).endswith('.txt'):
                    output_path = output_path.with_suffix('.docx')
                
                doc.save(str(output_path))
                
            else:
                # Create simple NCR document
                doc = Document()
                doc.add_heading('Non-Conformance Report (NCR)', 0)
                
                doc.add_heading('NCR Details', level=1)
                doc.add_paragraph(f"NCR Number: {data.get('ncr_number', '')}")
                doc.add_paragraph(f"Date: {data.get('date', '')}")
                doc.add_paragraph(f"Project: {data.get('project_name', 'N/A')}")
                doc.add_paragraph(f"Location: {data.get('location', 'N/A')}")
                doc.add_paragraph(f"Contractor: {data.get('contractor', 'N/A')}")
                
                doc.add_heading('Non-Conformance Description', level=1)
                doc.add_paragraph(data.get('issue_description', ''))
                
                doc.add_heading('Severity', level=1)
                doc.add_paragraph(data.get('severity', 'Medium'))
                
                doc.add_heading('Corrective Actions Required', level=1)
                doc.add_paragraph(data.get('corrective_actions', 'To be determined'))
                
                doc.add_heading('Generated Information', level=1)
                doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                doc.add_paragraph("Generated by: ASB Document Automation System")
                
                # Change extension to .docx
                if str(output_path).endswith('.txt'):
                    output_path = output_path.with_suffix('.docx')
                
                doc.save(str(output_path))
            
            logger.info("NCR document generated successfully", output_path=str(output_path))
            
            return output_path
            
        except Exception as e:
            logger.error("NCR generation failed", error=str(e))
            raise GenerationError(f"Failed to generate NCR: {e}", document_type="NCR")
    
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """Validate NCR data contains required fields."""
        return all(field in data and data[field] for field in self.required_fields)
    
    def get_required_fields(self) -> list[str]:
        """Get required fields for NCR."""
        return self.required_fields
