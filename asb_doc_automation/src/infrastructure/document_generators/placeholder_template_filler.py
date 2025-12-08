"""
Placeholder Template Filler - Uses find/replace for reliable filling
Searches for patterns like "Label: _____" and replaces with "Label: Value"
"""
from docx import Document
from typing import Dict, Any
from pathlib import Path
import structlog
import re

logger = structlog.get_logger(__name__)


class PlaceholderTemplateFiller:
    """Fill Word templates by finding and replacing text patterns"""
    
    def __init__(self, template_path: str):
        """Initialize with template path"""
        self.template_path = Path(template_path)
        self.doc = None
    
    def load_template(self):
        """Load the Word template"""
        try:
            self.doc = Document(str(self.template_path))
            logger.info("Template loaded", path=str(self.template_path))
            return True
        except Exception as e:
            logger.error("Failed to load template", error=str(e), path=str(self.template_path))
            return False
    
    def _replace_in_paragraph(self, paragraph, search_text, replace_text):
        """Replace text in a paragraph while preserving formatting"""
        if search_text.lower() in paragraph.text.lower():
            # Find the text (case insensitive)
            for run in paragraph.runs:
                if search_text.lower() in run.text.lower():
                    run.text = run.text.replace(search_text, replace_text)
                    # Also try case insensitive
                    run.text = re.sub(re.escape(search_text), replace_text, run.text, flags=re.IGNORECASE)
    
    def _replace_in_table_cell(self, cell, search_pattern, replace_text):
        """Replace text in a table cell"""
        for paragraph in cell.paragraphs:
            # Try exact match first
            if search_pattern.lower() in paragraph.text.lower():
                for run in paragraph.runs:
                    run.text = re.sub(re.escape(search_pattern), replace_text, run.text, flags=re.IGNORECASE)
                return True
        return False
    
    def fill_template(self, data: Dict[str, Any], output_path: str) -> bool:
        """
        Fill template by finding and replacing patterns
        
        Looks for patterns like:
        - "Label: _____" -> "Label: Value"
        - "Label :" -> "Label : Value"
        - "Label" (in header) -> "Value"
        """
        try:
            if not self.load_template():
                return False
            
            logger.info("=" * 80)
            logger.info("STARTING PLACEHOLDER REPLACEMENT")
            logger.info("Data keys", keys=list(data.keys()))
            logger.info("=" * 80)
            
            filled_count = 0
            
            # Define field mappings for templates
            # Format: "template_field_text": data_key
            field_mappings = {
                # Method Statement
                "Date": "date",
                "Issued by:": "issued_by",
                "Checked by:": "checked_by",
                "Signature": "signature",
                "Contents": "contents",
                "Rev. No": "rev_no",
                "Main Contractor": "main_contractor",
                "Supervision Consultant's Review & Approval:": "supervision_consultant_review",
                "Supervision Consultant": "supervision_consultant_review",
                
                # NCR
                "Issued To": "issued_to",
                "Date of Issue": "date_of_issue",
                "Copy To": "copy_to",
                "Subject": "subject",
                "Project": "project_name",
                "Person Responsible": "person_responsible",
                "Cost Impact": "cost_impact",
                "NCR Ref.": "ncr_ref",
                "Identified By :": "identified_by",
                "Identified By": "identified_by",
                "Department :": "department",
                "Department": "department",
                "Proposed By :": "proposed_by",
                "Proposed By": "proposed_by",
                "Verified By :": "verified_by",
                "Verified By": "verified_by",
                "Reviewed By :": "reviewed_by",
                "Reviewed By": "reviewed_by",
                "Answered By :": "proposed_by",
                "Answered By": "proposed_by",
                "CORRECTIVE ACTION": "corrective_action",
                "DESCRIPTION OF NON-CONFORMANCE": "description",
                "ROOT CAUSE OF NON-CONFORMANCE": "description",
                
                # RFI
                "PROJECT NAME:": "project_name",
                "Ref. No.:": "ref_no",
                "Rev.:": "rev",
                "Date:": "date",
                "RFI SUBJECT:": "rfi_subject",
                "Trades / Discipline:": "trades",
                "Reference Document:": "reference_document",
                "Details of RFI:": "details",
                "Attached Documents:": "attached_documents",
                "PREPARED BY:": "prepared_by",
                "CHECKED BY:": "checked_by",
                "RECEIVED BY:": "received_by",
                "PO No.": "po_no",
                "CONSULTANTS' RESPONSE": "consultants_response",
                "CONSULTANTS RESPONSE": "consultants_response",
                "MP ENGINEER REP.": "mp_engineer_rep",
                "MP ENGINEER REP.:": "mp_engineer_rep",
                "MP PROJECT MANAGER": "mp_project_manager",
                "MP PROJECT MANAGER:": "mp_project_manager",
                "CLIENT APPROVAL": "client_approval",
                "CLIENT APPROVAL.": "client_approval",
                "CLIENT APPROVAL.:": "client_approval",
            }
            
            # Track filled cells to avoid duplicates from merged cells
            filled_cells = set()
            
            # Process all tables
            for table_idx, table in enumerate(self.doc.tables):
                for row_idx, row in enumerate(table.rows):
                    for cell_idx, cell in enumerate(row.cells):
                        # Skip if this cell was already filled (merged cell duplicate)
                        cell_key = (table_idx, row_idx, cell_idx)
                        if cell_key in filled_cells:
                            continue
                        
                        cell_text = cell.text.strip()
                        
                        # Try to match against field mappings
                        for field_pattern, data_key in field_mappings.items():
                            # Normalize apostrophes for comparison (both curly U+2019/U+2018 and regular ')
                            normalized_pattern = field_pattern.lower().replace('\u2019', "'").replace('\u2018', "'")
                            normalized_cell = cell_text.lower().replace('\u2019', "'").replace('\u2018', "'")
                            
                            if normalized_pattern in normalized_cell:
                                # Check if we have data for this field
                                value = None
                                
                                # Try exact data key match
                                if data_key in data:
                                    value = data[data_key]
                                # Try with apostrophe version
                                elif data_key.replace('_', "'") in data:
                                    value = data[data_key.replace('_', "'")]
                                # Try variations
                                elif data_key.replace('_', ' ') in data:
                                    value = data[data_key.replace('_', ' ')]
                                elif data_key.replace('_', '') in data:
                                    value = data[data_key.replace('_', '')]
                                
                                if value:
                                    # Check if this is a header row that needs next-row filling
                                    # 1. All caps without colon (like "CONSULTANTS' RESPONSE")
                                    # 2. Special long header labels with colon (like "Supervision Consultant's Review & Approval:")
                                    is_header_row = (
                                        (field_pattern.isupper() and not field_pattern.endswith(':')) or
                                        (len(field_pattern) > 30 and field_pattern.endswith(':'))
                                    )
                                    
                                    # For header rows, check if next row exists and is empty - fill that instead
                                    target_row_idx = row_idx
                                    if is_header_row and row_idx + 1 < len(table.rows):
                                        next_row = table.rows[row_idx + 1]
                                        # Check if next row is mostly empty (just whitespace/newlines, no actual content)
                                        if all(len(c.text.strip()) == 0 or c.text.strip().replace('\n', '').strip() == '' for c in next_row.cells):
                                            target_row_idx = row_idx + 1
                                            logger.debug("  → Header detected, filling next row", 
                                                       header_row=row_idx, target_row=target_row_idx)
                                            # Mark ALL cells in current header row as processed (handles merged cells)
                                            for i in range(len(table.rows[row_idx].cells)):
                                                filled_cells.add((table_idx, row_idx, i))
                                    
                                    target_row = table.rows[target_row_idx]
                                    target_cell = target_row.cells[cell_idx]
                                    
                                    # Check if next cell is just ":" - if so, fill cell after that
                                    if target_row_idx == row_idx and cell_idx + 1 < len(target_row.cells):
                                        next_cell = target_row.cells[cell_idx + 1]
                                        if next_cell.text.strip() == ':':
                                            # Skip the colon cell, fill the one after that
                                            if cell_idx + 2 < len(target_row.cells):
                                                target_cell = target_row.cells[cell_idx + 2]
                                    
                                    # Clear the target cell and write value
                                    for paragraph in target_cell.paragraphs:
                                        for run in paragraph.runs:
                                            run.text = ''
                                    
                                    # Get first paragraph to write to
                                    if target_cell.paragraphs:
                                        p = target_cell.paragraphs[0]
                                        p.text = str(value)
                                    
                                    # Mark all cells in this row with same cell_idx as filled (merged cells)
                                    for check_cell_idx, check_cell in enumerate(target_row.cells):
                                        if check_cell.text == target_cell.text:
                                            filled_cells.add((table_idx, target_row_idx, check_cell_idx))
                                    
                                    filled_count += 1
                                    logger.info("✓ Filled field",
                                              field=field_pattern,
                                              table=table_idx,
                                              row=target_row_idx,
                                              cell=cell_idx,
                                              value=str(value)[:50])
                                    break  # Move to next cell
            
            # Save filled template
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            self.doc.save(str(output_file))
            
            logger.info("=" * 80)
            logger.info("Template filled successfully", 
                       output=str(output_file), 
                       fields_filled=filled_count)
            logger.info("=" * 80)
            return True
            
        except Exception as e:
            logger.error("Template filling failed", error=str(e))
            return False
