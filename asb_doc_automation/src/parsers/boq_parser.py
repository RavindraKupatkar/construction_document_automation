"""Parser for BOQ Extract document"""
from docx import Document
from typing import Dict, List, Any
import structlog

logger = structlog.get_logger(__name__)


class BOQParser:
    """Extract structured data from BOQ documents"""
    
    def __init__(self, boq_path: str):
        self.boq_path = boq_path
        self.doc = None
        self.items = []
        
    def parse(self) -> Dict[str, Any]:
        """Parse BOQ document and extract items"""
        try:
            self.doc = Document(self.boq_path)
            logger.info("BOQ document loaded", path=self.boq_path)
            
            # Extract items from tables
            for table in self.doc.tables:
                self._parse_table(table)
            
            return {
                "items": self.items,
                "total_items": len(self.items),
                "summary": self._generate_summary()
            }
            
        except Exception as e:
            logger.error("Failed to parse BOQ", error=str(e))
            return {"items": [], "total_items": 0, "summary": {}}
    
    def _parse_table(self, table):
        """Parse BOQ table and extract items"""
        # Skip header row (row 0)
        for i, row in enumerate(table.rows):
            if i == 0:  # Header row
                continue
                
            cells = [cell.text.strip() for cell in row.cells]
            
            if len(cells) >= 6 and cells[0]:  # Valid item row
                try:
                    item = {
                        "item_no": cells[0],
                        "description": cells[1],
                        "unit": cells[2],
                        "quantity": cells[3],
                        "unit_rate": cells[4],
                        "total": cells[5]
                    }
                    self.items.append(item)
                    logger.debug("BOQ item parsed", item_no=item["item_no"])
                except Exception as e:
                    logger.warning("Failed to parse BOQ row", row=i, error=str(e))
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Generate summary of BOQ items"""
        materials = []
        activities = []
        
        for item in self.items:
            desc = item["description"].lower()
            
            # Extract material types
            if "block" in desc:
                materials.append(f"Hollow concrete blocks - {item['quantity']} {item['unit']}")
            if "plaster" in desc:
                materials.append(f"Cement plaster - {item['description']}")
            if "paint" in desc:
                materials.append(f"Emulsion paint - {item['quantity']} {item['unit']}")
            
            # Extract activities
            activities.append(item["description"])
        
        return {
            "materials": materials,
            "activities": activities,
            "scope": "Blockwork & Plastering Works"
        }
    
    def get_materials_list(self) -> List[str]:
        """Get formatted list of materials"""
        materials = []
        for item in self.items:
            desc = item["description"]
            qty = item["quantity"]
            unit = item["unit"]
            materials.append(f"- {desc}: {qty} {unit}")
        return materials
    
    def get_work_items(self) -> List[str]:
        """Get list of work items for procedures"""
        return [item["description"] for item in self.items]
