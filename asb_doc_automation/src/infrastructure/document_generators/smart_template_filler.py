"""
Smart Template Filler - Handles table-based templates
Finds labeled cells and fills adjacent cells with data
"""
from docx import Document
from typing import Dict, Any, Optional
from pathlib import Path
import re
import structlog

logger = structlog.get_logger(__name__)


class SmartTemplateFiller:
    """Fill Word templates by detecting table structure and labels"""
    
    def __init__(self, template_path: str):
        """Initialize with template path"""
        self.template_path = Path(template_path)
        self.doc = None
        self.field_mappings = {}
    
    def _clear_cell_content(self, cell):
        """Clear cell content including underscores and placeholders"""
        # Clear all paragraphs in the cell
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.text = ''
    
    def _is_first_merged_cell(self, table, row_idx, cell_idx):
        """Check if this is the first cell in a merged group"""
        # If this cell's text equals previous cell's text and they're in same row,
        # they're likely merged. Only fill if we're the first one.
        row = table.rows[row_idx]
        if cell_idx > 0:
            # Check if previous cells have same text (meaning we're in a merged group)
            current_cell = row.cells[cell_idx]
            prev_cell = row.cells[cell_idx - 1]
            # If cells share same text content, they're merged - only fill first
            if current_cell.text.strip() == prev_cell.text.strip() and len(current_cell.text.strip()) > 0:
                return False
        return True
        
    def load_template(self):
        """Load the Word template"""
        try:
            self.doc = Document(str(self.template_path))
            logger.info("Template loaded", path=str(self.template_path))
            return True
        except Exception as e:
            logger.error("Failed to load template", error=str(e))
            return False
    
    def detect_fields(self) -> Dict[str, Any]:
        """
        Detect fillable fields in the template by analyzing table structure
        Returns mapping of field labels to their cell locations
        """
        field_map = {}
        
        if not self.doc:
            return field_map
        
        for table_idx, table in enumerate(self.doc.tables):
            for row_idx, row in enumerate(table.rows):
                for cell_idx, cell in enumerate(row.cells):
                    text = cell.text.strip()
                    
                    # Common field patterns
                    patterns = [
                        r"(.+?):",  # "Project Name:"
                        r"(.+?)\s*-\s*$",  # "Project Name -"
                        r"^([A-Z][A-Za-z\s'\u2019]+)$"  # "PROJECT NAME" or "CONSULTANTS' RESPONSE" (handles regular ' and curly ')
                    ]
                    
                    for pattern in patterns:
                        match = re.match(pattern, text)
                        if match and len(text) > 2:
                            label = match.group(1).strip()
                            
                            # Normalize apostrophes in label (convert curly U+2019 to regular U+0027)
                            label_normalized = label.replace("\u2019", "'").replace("\u2018", "'")
                            
                            # Check if this is a header row (all caps, no colon) with empty row below
                            is_header = text.isupper() and ':' not in text and len(text) > 5
                            target_row_idx = row_idx
                            
                            if is_header and row_idx + 1 < len(table.rows):
                                # Check if next row is mostly empty
                                next_row = table.rows[row_idx + 1]
                                next_row_text = ' '.join([c.text.strip() for c in next_row.cells])
                                if len(next_row_text) < 10:  # Mostly empty
                                    target_row_idx = row_idx + 1  # Fill the next row
                            
                            # Store location info (using normalized label as key)
                            field_map[label_normalized.lower()] = {
                                "label": label,
                                "table_idx": table_idx,
                                "row_idx": target_row_idx,
                                "cell_idx": cell_idx,
                                "original_text": text,
                                "is_header": is_header
                            }
                            break
        
        self.field_mappings = field_map
        logger.info("Fields detected", count=len(field_map), fields=list(field_map.keys()))
        return field_map
    
    def map_data_to_fields(self, data: Dict[str, Any], llm_client=None) -> Dict[str, str]:
        """
        Map extracted data to template fields
        Uses fuzzy matching and optionally LLM for intelligent mapping
        """
        logger.info("=" * 80)
        logger.info("STARTING DATA MAPPING")
        logger.info("Available data keys", keys=list(data.keys()))
        logger.info("Detected template fields", fields=list(self.field_mappings.keys()))
        mappings = {}
        
        # Comprehensive field mapping rules
        field_mappings_rules = {
            "project name": ["project_name", "project", "project_title"],
            "date": ["date", "dated", "inspection_date", "date_of_issue"],
            "location": ["location", "area", "building", "zone"],
            "contractor": ["contractor", "vendor", "supplier", "main_contractor"],
            "description": ["description", "issue_description", "observation", "remark"],
            "rfi subject": ["rfi_subject", "subject", "topic", "issue_description"],
            "reference document": ["reference_document", "reference", "drawing", "spec"],
            "ref. no.": ["ref_no", "reference_number", "rfi_number", "ncr_ref"],
            "trades / discipline": ["trades", "discipline", "trade", "contractor", "trades / discipline"],
            "details of rfi": ["details", "description", "issue_description", "question", "details_of_query", "details of rfi"],
            "po no": ["po_no", "purchase_order", "po_number"],
            "rev.": ["revision", "rev", "version", "rev.", "rev_no"],
            "attached documents": ["attached_documents", "attachments", "documents"],
            # Response fields - with apostrophe variations
            "consultants' response": ["consultants' response", "consultant_response", "consultants_response", "consultant_reply", "engineer_response", "consultant_answer"],
            "contractor's response": ["contractor's response", "contractor_response", "contractors_response", "contractor_reply", "contractor_action"],
            "mp engineer rep.": ["mp_engineer_rep", "engineer_rep", "engineer_response", "mp engineer rep."],
            "mp project manager": ["mp_project_manager", "project_manager", "mp project manager", "pm_response", "pm_approval"],
            "client approval.": ["client_approval", "client approval.", "client_response", "owner_approval"],
            "prepared by": ["prepared_by", "preparer", "submitted_by", "prepared by"],
            "checked by": ["checked_by", "reviewer", "verified_by", "checked by"],
            "received by": ["received_by", "recipient", "acknowledged_by", "received by"],
            # NCR specific
            "issued to": ["issued_to", "issued to"],
            "date of issue": ["date_of_issue", "date of issue"],
            "copy to": ["copy_to", "copy to"],
            "subject": ["subject", "rfi_subject", "issue"],
            "project": ["project", "project_name"],
            "person responsible": ["person_responsible", "person responsible"],
            "cost impact": ["cost_impact", "cost impact"],
            "ncr ref.": ["ncr_ref", "ncr ref.", "ref_no"],
            # Method Statement specific
            "issued by": ["issued_by", "issued by"],
            "signature": ["signature", "sign"],
            "contents": ["contents", "content"],
            "main contractor": ["main_contractor", "main contractor", "contractor"],
        }
        
        # Match data fields to template fields
        for data_key, data_value in data.items():
            if not data_value or data_value == "":
                logger.debug("Skipping empty data field", key=data_key)
                continue
            
            data_key_lower = data_key.lower().replace("_", " ")
            
            # Normalize apostrophes (both curly U+2019/U+2018 and regular U+0027)
            data_key_normalized = data_key_lower.replace("\u2019", "'").replace("\u2018", "'")
            
            logger.debug("Processing data key", 
                        original=data_key, 
                        normalized=data_key_normalized, 
                        value=str(data_value)[:50])
            
            # Try exact match first
            if data_key_normalized in self.field_mappings:
                mappings[data_key_normalized] = data_value
                logger.info("✓ EXACT MATCH", data_key=data_key, template_field=data_key_normalized)
                continue
            
            # Try mapping rules
            matched = False
            for template_field, data_field_variants in field_mappings_rules.items():
                # Normalize template field key too
                template_field_normalized = template_field.replace("\u2019", "'").replace("\u2018", "'")
                
                if template_field_normalized in self.field_mappings:
                    if data_key_normalized in data_field_variants or data_key in data_field_variants:
                        mappings[template_field_normalized] = data_value
                        logger.info("✓ RULE MATCH", 
                                   data_key=data_key, 
                                   template_field=template_field_normalized,
                                   matched_variant=data_key_normalized if data_key_normalized in data_field_variants else data_key)
                        matched = True
                        break
            
            if not matched:
                logger.warning("✗ NO MATCH FOUND", data_key=data_key, normalized=data_key_normalized)
        
        logger.info("=" * 80)
        logger.info("MAPPING COMPLETE", 
                   total_mappings=len(mappings), 
                   mapped_fields=list(mappings.keys()))
        logger.info("=" * 80)
        return mappings
    
    def fill_template(self, data: Dict[str, Any], output_path: str) -> bool:
        """
        Fill the template with provided data
        
        Args:
            data: Dictionary of field values
            output_path: Where to save filled template
            
        Returns:
            Success boolean
        """
        try:
            if not self.doc:
                if not self.load_template():
                    return False
            
            # Detect fields if not done
            if not self.field_mappings:
                self.detect_fields()
            
            # Map data to fields
            mappings = self.map_data_to_fields(data)
            
            logger.info("=" * 80)
            logger.info("STARTING CELL FILLING")
            logger.info("=" * 80)
            
            # Fill the fields
            filled_count = 0
            for field_name, value in mappings.items():
                if field_name in self.field_mappings:
                    field_info = self.field_mappings[field_name]
                    
                    table = self.doc.tables[field_info["table_idx"]]
                    row = table.rows[field_info["row_idx"]]
                    cell_idx = field_info["cell_idx"]
                    
                    label = field_info['original_text']
                    is_header = field_info.get('is_header', False)
                    
                    # DEBUG: Show row structure
                    row_cells_preview = [(i, c.text.strip()[:40]) for i, c in enumerate(row.cells)]
                    logger.info("→ Processing field", 
                               field=field_name,
                               table=field_info["table_idx"],
                               row=field_info["row_idx"],
                               label=label,
                               is_header=is_header,
                               row_cells=row_cells_preview,
                               target_cell_idx=cell_idx,
                               value_to_fill=str(value)[:50])
                    
                    # Strategy: Try to find the next cell or fill same cell
                    # Check if next cell exists and is mostly empty
                    next_cell_idx = cell_idx + 1
                    use_next_cell = False
                    
                    if next_cell_idx < len(row.cells):
                        next_cell = row.cells[next_cell_idx]
                        next_cell_text = next_cell.text.strip()
                        # Use next cell if it's empty or very short
                        if len(next_cell_text) < 3 or next_cell_text == ':':
                            use_next_cell = True
                            logger.debug("  → Next cell is empty/short", 
                                       next_cell_text=next_cell_text,
                                       next_cell_len=len(next_cell_text))
                    else:
                        logger.debug("  → No next cell available", total_cells=len(row.cells))
                    
                    if use_next_cell:
                        # Fill the next cell (keep label in current cell)
                        target_cell = row.cells[next_cell_idx]
                        
                        # Only fill if this is the first cell in a merged group
                        if self._is_first_merged_cell(table, field_info["row_idx"], next_cell_idx):
                            self._clear_cell_content(target_cell)
                            target_cell.text = str(value)
                            logger.info("  ✓ Filled NEXT cell", 
                                       cell_idx=next_cell_idx,
                                       strategy="adjacent_cell")
                        else:
                            logger.debug("  → Skipping merged cell", cell_idx=next_cell_idx)
                    else:
                        # Fill same cell, append after label
                        target_cell = row.cells[cell_idx]
                        
                        # Only fill if this is the first cell in a merged group
                        if not self._is_first_merged_cell(table, field_info["row_idx"], cell_idx):
                            logger.debug("  → Skipping merged cell", cell_idx=cell_idx)
                        else:
                            # Clear cell content (removes underscores, etc.)
                            self._clear_cell_content(target_cell)
                            
                            # Add content based on field type
                            if is_header:
                                # For header rows, just fill the value (no label needed)
                                target_cell.text = str(value)
                                logger.info("  ✓ Filled SAME cell (header)", 
                                           cell_idx=cell_idx,
                                           strategy="header_replace")
                            elif label.endswith(':'):
                                target_cell.text = f"{label} {value}"
                                logger.info("  ✓ Filled SAME cell (append after colon)", 
                                           cell_idx=cell_idx,
                                           strategy="append_with_colon")
                            else:
                                target_cell.text = f"{label}: {value}"
                                logger.info("  ✓ Filled SAME cell (append with colon)", 
                                           cell_idx=cell_idx,
                                           strategy="append_add_colon")
                    
                    filled_count += 1
            
            # Save filled template
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            self.doc.save(str(output_file))
            
            logger.info("Template filled successfully", 
                       output=str(output_file), 
                       fields_filled=filled_count)
            return True
            
        except Exception as e:
            logger.error("Failed to fill template", error=str(e))
            return False
    
    def get_empty_template_structure(self) -> str:
        """Return string representation of template structure for debugging"""
        if not self.doc:
            return "Template not loaded"
        
        output = []
        output.append("TEMPLATE STRUCTURE:\n")
        
        for table_idx, table in enumerate(self.doc.tables):
            output.append(f"\nTable {table_idx + 1}:")
            for row_idx, row in enumerate(table.rows):
                cells = [cell.text.strip()[:40] for cell in row.cells]
                output.append(f"  Row {row_idx}: {' | '.join(cells)}")
        
        return "\n".join(output)
