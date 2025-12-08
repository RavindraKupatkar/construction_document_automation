"""Parser for Project Details document"""
from docx import Document
from typing import Dict, Any
import structlog

logger = structlog.get_logger(__name__)


class ProjectDetailsParser:
    """Extract structured data from Project Details documents"""
    
    def __init__(self, details_path: str):
        self.details_path = details_path
        self.doc = None
        self.details = {}
        
    def parse(self) -> Dict[str, Any]:
        """Parse project details document"""
        try:
            self.doc = Document(self.details_path)
            logger.info("Project details loaded", path=self.details_path)
            
            # Extract text from paragraphs
            text_content = "\n".join([p.text for p in self.doc.paragraphs if p.text.strip()])
            
            # Parse key information
            self.details = self._extract_details(text_content)
            
            return self.details
            
        except Exception as e:
            logger.error("Failed to parse project details", error=str(e))
            return {}
    
    def _extract_details(self, text: str) -> Dict[str, Any]:
        """Extract structured details from text"""
        details = {
            "project_name": "",
            "location": "",
            "client": "",
            "consultant": "",
            "main_contractor": "",
            "sub_contractor": "",
            "activity": "",
            "scope": [],
            "references": [],
            "materials": [],
            "manpower": []
        }
        
        lines = text.split("\n")
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
            
            # Extract key-value pairs
            if "Project Name:" in line:
                details["project_name"] = line.split("Project Name:")[-1].strip()
            elif "Location:" in line:
                details["location"] = line.split("Location:")[-1].strip()
            elif "Client:" in line:
                details["client"] = line.split("Client:")[-1].strip()
            elif "Consultant:" in line:
                details["consultant"] = line.split("Consultant:")[-1].strip()
            elif "Main Contractor:" in line:
                details["main_contractor"] = line.split("Main Contractor:")[-1].strip()
            elif "Sub-Contractor:" in line:
                details["sub_contractor"] = line.split("Sub-Contractor:")[-1].strip()
            
            # Detect sections
            elif "Scope of Works" in line:
                current_section = "scope"
            elif "References" in line:
                current_section = "references"
            elif "Materials Proposed" in line:
                current_section = "materials"
            elif "Manpower" in line or "Equipment" in line:
                current_section = "manpower"
            elif "Activity for Method Statement" in line:
                current_section = "activity"
            
            # Add content to sections
            elif line.startswith("-") or line.startswith("•"):
                content = line.lstrip("-•").strip()
                if current_section == "scope":
                    details["scope"].append(content)
                elif current_section == "references":
                    details["references"].append(content)
                elif current_section == "materials":
                    details["materials"].append(content)
                elif current_section == "manpower":
                    details["manpower"].append(content)
            elif current_section == "activity" and "Blockwork" in line:
                details["activity"] = line
        
        logger.info("Project details extracted", project=details.get("project_name"))
        return details
    
    def get_project_info(self) -> str:
        """Get formatted project information"""
        return f"""Project: {self.details.get('project_name', 'N/A')}
Location: {self.details.get('location', 'N/A')}
Client: {self.details.get('client', 'N/A')}
Contractor: {self.details.get('sub_contractor', 'N/A')}"""
