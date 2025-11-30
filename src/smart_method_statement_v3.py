"""
Smart Method Statement Generator V3 - Recreate from Scratch.
Creates a fresh .docx file with comprehensive Method Statement structure.
"""

from pathlib import Path
from typing import Dict, Any, List
from .utils import get_paths, read_docx_text, safe_import_docx
from .smart_method_statement import parse_boq_smart, parse_project_details_smart, generate_work_procedures_smart

def create_method_statement_from_scratch(boq_path: Path, project_details_path: Path, output_path: Path) -> Path:
    """
    Create a fresh Method Statement .docx file with comprehensive structure.
    
    Args:
        boq_path: Path to BOQ document
        project_details_path: Path to Project Details document
        output_path: Path to save the filled Method Statement
        
    Returns:
        Path: Output path
    """
    docx = safe_import_docx()
    if not docx:
        print("⚠ python-docx not found. Cannot create .docx.")
        return output_path

    # Parse Data
    boq_text = read_docx_text(boq_path)
    project_text = read_docx_text(project_details_path)
    
    boq_data = parse_boq_smart(boq_text)
    project_data = parse_project_details_smart(project_text)
    procedures = generate_work_procedures_smart(boq_data["scope"], boq_data["materials"])

    # Create Document
    doc = docx.Document()
    
    # Title
    title = doc.add_heading("METHOD STATEMENT", 0)
    title.alignment = 1 # Center
    subtitle = doc.add_paragraph("Blockwork and Plastering Works")
    subtitle.alignment = 1
    subtitle.style = 'Subtitle'
    
    doc.add_paragraph() # Spacer
    
    # 1. Project Information
    doc.add_heading("1. PROJECT INFORMATION", 1)
    table = doc.add_table(rows=5, cols=2)
    table.style = 'Table Grid'
    
    info_map = {
        "Project Name": project_data.get("project_name", "Unknown"),
        "Project Number": project_data.get("project_number", "N/A"),
        "Client": project_data.get("client", "N/A"),
        "Consultant": project_data.get("consultant", "N/A"),
        "Contractor": project_data.get("contractor", "Irakum"),
    }
    
    for i, (key, val) in enumerate(info_map.items()):
        row = table.rows[i]
        row.cells[0].text = key
        row.cells[0].paragraphs[0].runs[0].bold = True
        row.cells[1].text = val

    doc.add_paragraph()

    # 2. Scope of Work
    doc.add_heading("2. SCOPE OF WORK", 1)
    doc.add_paragraph("The scope of work includes the following activities:", style='Body Text')
    for item in boq_data["scope"]:
        doc.add_paragraph(item, style='List Bullet')

    # 3. References
    doc.add_heading("3. REFERENCES", 1)
    for ref in boq_data["references"]:
        doc.add_paragraph(ref, style='List Bullet')

    # 4. Materials & Equipment
    doc.add_heading("4. MATERIALS & EQUIPMENT", 1)
    doc.add_heading("4.1 Materials", 2)
    for mat in boq_data["materials"][:15]:
        doc.add_paragraph(mat, style='List Bullet')
        
    if boq_data["equipment"]:
        doc.add_heading("4.2 Equipment", 2)
        for eq in boq_data["equipment"]:
            doc.add_paragraph(eq, style='List Bullet')

    # 5. Work Procedure
    doc.add_heading("5. WORK PROCEDURE", 1)
    for step in procedures:
        if not step.strip(): continue
        
        if step[0].isdigit() and "." in step[:3]:
            # Main step (e.g., "1. PREPARATION")
            p = doc.add_paragraph(step)
            p.runs[0].bold = True
        else:
            # Sub-step
            doc.add_paragraph(step, style='List Bullet 2')

    # 6. Safety
    doc.add_heading("6. SAFETY REQUIREMENTS", 1)
    safety = [
        "All personnel shall attend site safety induction.",
        "Appropriate PPE (Helmet, Safety Shoes, Hi-Viz Vest, Gloves) to be worn at all times.",
        "Work area to be kept clean and free from obstructions.",
        "Scaffolding to be inspected and tagged before use.",
        "Electrical tools to be inspected and color-coded."
    ]
    for item in safety:
        doc.add_paragraph(item, style='List Bullet')

    # 7. Quality Control
    doc.add_heading("7. QUALITY CONTROL", 1)
    qc = [
        "Material Inspection Request (MIR) to be approved before use.",
        "Work Inspection Request (WIR) to be raised for each stage.",
        "Checklist to be followed for all activities.",
        "Non-conformance to be rectified immediately."
    ]
    for item in qc:
        doc.add_paragraph(item, style='List Bullet')

    # Save
    doc.save(str(output_path))
    return output_path
