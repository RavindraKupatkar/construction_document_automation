"""
Method Statement Generator using BOQ and Project Details
Generates comprehensive Method Statement with LLM assistance
"""
from typing import Dict, Any
import structlog
from groq import Groq
import os

from src.parsers.boq_parser import BOQParser
from src.parsers.project_details_parser import ProjectDetailsParser
from src.infrastructure.document_generators.smart_template_filler import SmartTemplateFiller

logger = structlog.get_logger(__name__)


class MethodStatementGenerator:
    """Generate Method Statement from BOQ and Project Details"""
    
    def __init__(self, boq_path: str, project_details_path: str, groq_api_key: str = None):
        self.boq_path = boq_path
        self.project_details_path = project_details_path
        self.groq_api_key = groq_api_key or os.getenv("GROQ_API_KEY")
        self.llm_client = Groq(api_key=self.groq_api_key) if self.groq_api_key else None
        
    def generate(self, template_path: str, output_path: str) -> bool:
        """
        Generate Method Statement document
        
        Args:
            template_path: Path to Method Statement template
            output_path: Where to save filled document
            
        Returns:
            Success boolean
        """
        try:
            # Parse input documents
            logger.info("Parsing BOQ and Project Details")
            boq_parser = BOQParser(self.boq_path)
            project_parser = ProjectDetailsParser(self.project_details_path)
            
            boq_data = boq_parser.parse()
            project_data = project_parser.parse()
            
            # Generate Method Statement content using LLM
            logger.info("Generating Method Statement content with LLM")
            ms_content = self._generate_content_with_llm(boq_data, project_data)
            
            # Fill template
            logger.info("Filling Method Statement template")
            filler = SmartTemplateFiller(template_path)
            result = filler.fill_template(ms_content, output_path)
            
            if result:
                logger.info("Method Statement generated successfully", output=output_path)
            else:
                logger.error("Failed to generate Method Statement")
                
            return result
            
        except Exception as e:
            logger.error("Method Statement generation failed", error=str(e))
            return False
    
    def _generate_content_with_llm(self, boq_data: Dict, project_data: Dict) -> Dict[str, Any]:
        """Use LLM to generate comprehensive Method Statement content"""
        
        # Prepare context for LLM
        context = self._prepare_context(boq_data, project_data)
        
        if not self.llm_client:
            logger.warning("No LLM client, using basic content generation")
            return self._generate_basic_content(boq_data, project_data)
        
        try:
            # Generate scope
            scope = self._generate_scope_with_llm(context)
            
            # Generate work procedure
            work_procedure = self._generate_procedure_with_llm(context)
            
            # Generate safety requirements
            safety = self._generate_safety_with_llm(context)
            
            # Generate quality control
            quality = self._generate_quality_with_llm(context)
            
            # Compile all content
            return {
                "project_name": project_data.get("project_name"),
                "location": project_data.get("location"),
                "contractor": project_data.get("sub_contractor"),
                "activity": project_data.get("activity", "Blockwork & Plastering Works"),
                "scope": scope,
                "references": "\n".join(project_data.get("references", [])),
                "materials": "\n".join(boq_data["summary"]["materials"]),
                "work_procedure": work_procedure,
                "safety_requirements": safety,
                "quality_control": quality,
                "manpower": "\n".join(project_data.get("manpower", [])),
                "date": "07/12/2025"
            }
            
        except Exception as e:
            logger.error("LLM generation failed, using basic content", error=str(e))
            return self._generate_basic_content(boq_data, project_data)
    
    def _prepare_context(self, boq_data: Dict, project_data: Dict) -> str:
        """Prepare context string for LLM"""
        context = f"""
PROJECT: {project_data.get('project_name')}
LOCATION: {project_data.get('location')}
ACTIVITY: {project_data.get('activity')}

BOQ ITEMS:
"""
        for item in boq_data["items"]:
            context += f"- {item['description']}: {item['quantity']} {item['unit']}\n"
        
        context += f"\nSCOPE OF WORKS:\n"
        for scope in project_data.get("scope", []):
            context += f"- {scope}\n"
        
        context += f"\nMATERIALS:\n"
        for material in project_data.get("materials", []):
            context += f"- {material}\n"
        
        return context
    
    def _generate_scope_with_llm(self, context: str) -> str:
        """Generate scope section using LLM"""
        prompt = f"""Based on the following project information, write a concise SCOPE section for a Method Statement (3-4 sentences):

{context}

Write only the scope text, no formatting or headings:"""
        
        response = self.llm_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=300
        )
        
        return response.choices[0].message.content.strip()
    
    def _generate_procedure_with_llm(self, context: str) -> str:
        """Generate work procedure using LLM"""
        prompt = f"""Based on the following project information, write a detailed WORK PROCEDURE for blockwork and plastering (step-by-step, 8-10 steps):

{context}

Write numbered steps only, no heading:"""
        
        response = self.llm_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=800
        )
        
        return response.choices[0].message.content.strip()
    
    def _generate_safety_with_llm(self, context: str) -> str:
        """Generate safety requirements using LLM"""
        prompt = f"""Based on the following project information, write SAFETY REQUIREMENTS for blockwork and plastering work (5-6 key points):

{context}

Write bullet points only, no heading:"""
        
        response = self.llm_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=400
        )
        
        return response.choices[0].message.content.strip()
    
    def _generate_quality_with_llm(self, context: str) -> str:
        """Generate quality control section using LLM"""
        prompt = f"""Based on the following project information, write QUALITY CONTROL measures for blockwork and plastering (4-5 key points):

{context}

Write bullet points only, no heading:"""
        
        response = self.llm_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=400
        )
        
        return response.choices[0].message.content.strip()
    
    def _generate_basic_content(self, boq_data: Dict, project_data: Dict) -> Dict[str, Any]:
        """Generate basic content without LLM"""
        return {
            "project_name": project_data.get("project_name"),
            "location": project_data.get("location"),
            "contractor": project_data.get("sub_contractor"),
            "activity": "Blockwork & Plastering Works",
            "scope": "\n".join(project_data.get("scope", [])),
            "references": "\n".join(project_data.get("references", [])),
            "materials": "\n".join(boq_data["summary"]["materials"]),
            "work_procedure": """1. Prepare work area and set up scaffolding
2. Check and verify block dimensions and quality
3. Lay blocks with proper mortar joints
4. Apply internal plaster (15mm thickness)
5. Apply external plaster (20mm thickness)
6. Cure plaster surfaces adequately
7. Apply emulsion paint (2 coats)
8. Final inspection and cleanup""",
            "safety_requirements": """- Wear PPE at all times
- Ensure scaffolding stability
- Handle materials properly
- Maintain clean work area""",
            "quality_control": """- Verify material quality
- Check plaster thickness
- Ensure proper curing
- Final inspection""",
            "manpower": "\n".join(project_data.get("manpower", [])),
            "date": "07/12/2025"
        }
