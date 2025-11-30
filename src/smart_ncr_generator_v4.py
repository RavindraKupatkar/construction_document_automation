"""
Smart NCR Generator V4 - Recreate from Scratch.
Creates a fresh .docx file with the exact NCR structure, populated with smart data.
"""

from pathlib import Path
from typing import Dict, Any
from datetime import datetime, timedelta
from .utils import get_paths, safe_import_docx

def create_ncr_from_scratch(wir_data: Dict[str, Any], project_data: Dict[str, str], output_path: Path) -> Path:
    """
    Create a fresh NCR .docx file with identical structure to the template.
    
    Args:
        wir_data: WIR extraction data
        project_data: Project details
        output_path: Path to save the filled NCR
        
    Returns:
        Path: Output path
    """
    docx = safe_import_docx()
    if not docx:
        print("⚠ python-docx not found. Cannot create .docx.")
        return output_path

    # Prepare Data
    typed = wir_data.get("typed", {})
    remark = wir_data.get("handwritten_remark", "")
    
    project_name = project_data.get("project_name", typed.get("Project", "Unknown Project"))
    contractor = typed.get("Contractor", "Irakum")
    date_raised = typed.get("Date", datetime.now().strftime("%d/%m/%Y"))
    wir_no = typed.get("WIR No", "001").replace("N/A", "001")
    ncr_ref = f"NCR-{wir_no}"
    
    # Smart Inference
    desc_lower = remark.lower()
    if "cold joint" in desc_lower:
        root_cause = "Improper concrete pouring sequence and delay between truck mixers."
        qms_clause = "ISO 9001:2015 Cl. 8.5.1"
        dept = "Construction"
        action = "Rectification"
    elif "crack" in desc_lower:
        root_cause = "Thermal contraction or plastic shrinkage due to inadequate curing."
        qms_clause = "ISO 9001:2015 Cl. 8.5.1"
        dept = "Construction"
        action = "Repair"
    else:
        root_cause = "Failure to follow approved Method Statement."
        qms_clause = "ISO 9001:2015 Cl. 8.7"
        dept = "Construction"
        action = "Rectification"

    target_date = (datetime.strptime(date_raised, "%d/%m/%Y") + timedelta(days=7)).strftime("%d/%m/%Y")

    # Create Document
    doc = docx.Document()
    
    # Title
    title = doc.add_heading("NON-CONFORMANCE REPORT (NCR)", 0)
    title.alignment = 1 # Center
    
    # --- TABLE 1: HEADER INFO ---
    # Structure: 3 rows, 4 columns (merged visually)
    # Col 1: Label, Col 2: Value, Col 3: Label, Col 4: Value
    table1 = doc.add_table(rows=3, cols=4)
    table1.style = 'Table Grid'
    
    # Row 1
    row1 = table1.rows[0]
    row1.cells[0].text = "Issued To:"
    row1.cells[1].text = contractor
    row1.cells[2].text = "Date of Issue:"
    row1.cells[3].text = date_raised
    
    # Row 2
    row2 = table1.rows[1]
    row2.cells[0].text = "Copy To:"
    row2.cells[1].text = "Project Manager"
    row2.cells[2].text = "NCR Ref.:"
    row2.cells[3].text = ncr_ref
    
    # Row 3
    row3 = table1.rows[2]
    row3.cells[0].text = "Subject:"
    row3.cells[1].text = f"Non-Conformance: {remark[:20]}..."
    row3.cells[2].text = "Project:"
    row3.cells[3].text = project_name
    
    # Bold labels
    for row in table1.rows:
        row.cells[0].paragraphs[0].runs[0].bold = True
        row.cells[2].paragraphs[0].runs[0].bold = True

    doc.add_paragraph() # Spacer

    # --- TABLE 2: DETAILS ---
    # We'll build this row by row to match the complex structure
    table2 = doc.add_table(rows=1, cols=4)
    table2.style = 'Table Grid'
    
    # Row 1: Description Header
    r1 = table2.rows[0]
    r1.cells[0].merge(r1.cells[3])
    r1.cells[0].text = "DESCRIPTION OF NON-CONFORMANCE"
    r1.cells[0].paragraphs[0].runs[0].bold = True
    r1.cells[0].paragraphs[0].alignment = 0 # Left
    
    # Row 2: Description Value
    r2 = table2.add_row()
    r2.cells[0].merge(r2.cells[3])
    r2.cells[0].text = remark or "No description provided."
    
    # Row 3: QMS Clause
    r3 = table2.add_row()
    r3.cells[0].text = "QMS Clause Ref:"
    r3.cells[0].paragraphs[0].runs[0].bold = True
    r3.cells[1].merge(r3.cells[3])
    r3.cells[1].text = qms_clause
    
    # Row 4: Identified By
    r4 = table2.add_row()
    r4.cells[0].text = "Identified By:"
    r4.cells[0].paragraphs[0].runs[0].bold = True
    r4.cells[1].text = "Consultant"
    r4.cells[2].text = "Date:"
    r4.cells[2].paragraphs[0].runs[0].bold = True
    r4.cells[3].text = date_raised
    
    # Row 5: Root Cause Header
    r5 = table2.add_row()
    r5.cells[0].merge(r5.cells[3])
    r5.cells[0].text = "ROOT CAUSE OF NON-CONFORMANCE"
    r5.cells[0].paragraphs[0].runs[0].bold = True
    
    # Row 6: Root Cause Value
    r6 = table2.add_row()
    r6.cells[0].merge(r6.cells[3])
    r6.cells[0].text = root_cause
    
    # Row 7: Answered By Header
    r7 = table2.add_row()
    r7.cells[0].text = "Answered By:"
    r7.cells[0].paragraphs[0].runs[0].bold = True
    r7.cells[1].text = "Department:"
    r7.cells[1].paragraphs[0].runs[0].bold = True
    r7.cells[2].merge(r7.cells[3])
    r7.cells[2].text = "Date Identified:"
    r7.cells[2].paragraphs[0].runs[0].bold = True
    
    # Row 8: Answered By Value
    r8 = table2.add_row()
    r8.cells[0].text = "Site Engineer"
    r8.cells[1].text = dept
    r8.cells[2].merge(r8.cells[3])
    r8.cells[2].text = date_raised
    
    # Row 9: Proposed Action Header
    r9 = table2.add_row()
    r9.cells[0].text = "Proposed By:"
    r9.cells[0].paragraphs[0].runs[0].bold = True
    r9.cells[1].text = "Action For:"
    r9.cells[1].paragraphs[0].runs[0].bold = True
    r9.cells[2].text = "Target Date:"
    r9.cells[2].paragraphs[0].runs[0].bold = True
    r9.cells[3].text = "Start Date:"
    r9.cells[3].paragraphs[0].runs[0].bold = True
    
    # Row 10: Proposed Action Value
    r10 = table2.add_row()
    r10.cells[0].text = "Project Manager"
    r10.cells[1].text = action
    r10.cells[2].text = target_date
    r10.cells[3].text = date_raised
    
    # Row 11: Verification Header
    r11 = table2.add_row()
    r11.cells[0].merge(r11.cells[3])
    r11.cells[0].text = "VERIFICATION & EFFECTIVENESS OF CORRECTIVE ACTION"
    r11.cells[0].paragraphs[0].runs[0].bold = True
    
    # Row 12: Verification Value
    r12 = table2.add_row()
    r12.cells[0].merge(r12.cells[3])
    r12.cells[0].text = "Corrective action verified on site. Workmanship found acceptable and in compliance with specifications."
    
    # Row 13: Verified By
    r13 = table2.add_row()
    r13.cells[0].text = "Verified By:"
    r13.cells[0].paragraphs[0].runs[0].bold = True
    r13.cells[1].text = "QA Manager"
    r13.cells[2].text = "Date:"
    r13.cells[2].paragraphs[0].runs[0].bold = True
    r13.cells[3].text = target_date

    # Save
    doc.save(str(output_path))
    return output_path
