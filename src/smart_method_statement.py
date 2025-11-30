"""
Smart Method Statement Generator with intelligent BOQ parsing and field mapping.
Properly extracts materials, scope, and procedures from BOQ and Project Details.
"""

from pathlib import Path
from typing import Dict, Any, List
import re

from .utils import get_paths, read_docx_text, sanitize_text, safe_import_docx


def parse_boq_smart(boq_text: str) -> Dict[str, Any]:
    """
    Intelligently parse BOQ document to extract comprehensive information.
    
    Args:
        boq_text: Full text of BOQ document
        
    Returns:
        dict: Parsed BOQ data with scope, materials, quantities, and references
    """
    lines = [l.strip() for l in boq_text.splitlines() if l.strip()]
    
    result = {
        "project_title": "",
        "scope": [],
        "materials": [],
        "equipment": [],
        "references": ["Project Drawings", "Technical Specifications", "Approved Shop Drawings"],
        "work_items": [],
    }
    
    # Extract project title
    for line in lines[:10]:  # Check first 10 lines
        if any(keyword in line.lower() for keyword in ["project", "blockwork", "plastering"]):
            if len(line) < 100:  # Reasonable title length
                result["project_title"] = line
                break
    
    # Categorize lines into materials and work items
    for line in lines:
        line_lower = line.lower()
        
        # Skip headers and empty content
        if len(line) < 10 or any(skip in line_lower for skip in ["item", "description", "unit", "qty", "rate"]):
            continue
        
        # Identify materials
        if any(material in line_lower for material in [
            "block", "brick", "cement", "sand", "mortar", "aggregate",
            "plaster", "gypsum", "lime", "mesh", "wire", "rebar",
            "steel", "reinforcement", "tie", "anchor"
        ]):
            # Clean up the line
            cleaned = re.sub(r'\s+', ' ', line)
            if cleaned not in result["materials"]:
                result["materials"].append(cleaned)
        
        # Identify equipment
        if any(eq in line_lower for eq in [
            "mixer", "vibrator", "pump", "hoist", "scaffold",
            "trowel", "float", "level", "plumb"
        ]):
            cleaned = re.sub(r'\s+', ' ', line)
            if cleaned not in result["equipment"]:
                result["equipment"].append(cleaned)
        
        # Identify work items/scope
        if any(work in line_lower for work in [
            "construction", "installation", "laying", "application",
            "erection", "fixing", "placing", "finishing"
        ]):
            cleaned = re.sub(r'\s+', ' ', line)
            if cleaned not in result["work_items"]:
                result["work_items"].append(cleaned)
    
    # Generate scope from work items
    if result["work_items"]:
        result["scope"] = result["work_items"][:5]  # Top 5 work items
    else:
        result["scope"] = [
            "Blockwork construction as per approved drawings",
            "Plastering works including base and finish coats",
            "Quality control and inspection at each stage"
        ]
    
    # Ensure we have materials
    if not result["materials"]:
        result["materials"] = [
            "Concrete blocks (various sizes as per drawing)",
            "Cement mortar (1:4 ratio)",
            "Plastering mortar (1:3 ratio)",
            "Reinforcement mesh where specified",
            "Bonding agents and additives as specified"
        ]
    
    return result


def parse_project_details_smart(project_text: str) -> Dict[str, str]:
    """
    Intelligently parse Project Details document.
    
    Args:
        project_text: Full text of project details document
        
    Returns:
        dict: Project metadata
    """
    lines = [l.strip() for l in project_text.splitlines() if l.strip()]
    
    details = {
        "project_name": "",
        "project_number": "",
        "client": "",
        "consultant": "",
        "contractor": "",
        "location": "",
        "start_date": "",
        "completion_date": "",
    }
    
    for line in lines:
        line_lower = line.lower()
        
        # Extract project name
        if "project" in line_lower and ("name" in line_lower or "title" in line_lower):
            # Try to extract value after colon or dash
            match = re.search(r"[:–-]\s*(.+)", line)
            if match:
                details["project_name"] = sanitize_text(match.group(1))
        
        # Extract project number
        if "project" in line_lower and ("number" in line_lower or "no" in line_lower or "#"  in line):
            match = re.search(r"[:–-]\s*(.+)", line)
            if match:
                details["project_number"] = sanitize_text(match.group(1))
        
        # Extract client
        if "client" in line_lower and not details["client"]:
            match = re.search(r"[:–-]\s*(.+)", line)
            if match:
                details["client"] = sanitize_text(match.group(1))
        
        # Extract consultant
        if "consultant" in line_lower and not details["consultant"]:
            match = re.search(r"[:–-]\s*(.+)", line)
            if match:
                details["consultant"] = sanitize_text(match.group(1))
        
        # Extract contractor
        if "contractor" in line_lower and not details["contractor"]:
            match = re.search(r"[:–-]\s*(.+)", line)
            if match:
                details["contractor"] = sanitize_text(match.group(1))
        
        # Extract location
        if "location" in line_lower or "site" in line_lower:
            match = re.search(r"[:–-]\s*(.+)", line)
            if match:
                details["location"] = sanitize_text(match.group(1))
    
    return details


def generate_work_procedures_smart(scope: List[str], materials: List[str]) -> List[str]:
    """
    Generate detailed work procedures based on scope and materials.
    
    Args:
        scope: List of work scope items
        materials: List of materials being used
        
    Returns:
        list: Detailed step-by-step procedures
    """
    procedures = []
    
    # Determine work types from scope and materials
    has_blockwork = any("block" in item.lower() for item in scope + materials)
    has_plastering = any("plaster" in item.lower() for item in scope + materials)
    
    if has_blockwork:
        procedures.extend([
            "1. PREPARATION AND SETTING OUT",
            "   a) Clean and prepare the base/foundation surface",
            "   b) Set out block wall lines using string lines and theodolite",
            "   c) Mark door and window openings as per approved drawings",
            "   d) Prepare mortar mix as per approved mix design (1:4 cement:sand ratio)",
            "",
            "2. BLOCKWORK CONSTRUCTION",
            "   a) Lay first course on leveled mortar bed, check alignment and level",
            "   b) Continue laying blocks in stretcher bond pattern",
            "   c) Maintain 10mm mortar joints (horizontal and vertical)",
            "   d) Check verticality using plumb bob every course",
            "   e) Install wall ties and reinforcement as per drawing requirements",
            "   f) Provide lintel beams over openings as specified",
            "",
            "3. QUALITY CONTROL FOR BLOCKWORK",
            "   a) Check block dimensions and quality before use",
            "   b) Verify mortar strength (cube testing)",
            "   c) Ensure proper bonding at corners and junctions",
            "   d) Maintain alignment within ±5mm tolerance",
            "   e) Check verticality within ±10mm per 3m height",
            "",
        ])
    
    if has_plastering:
        procedures.extend([
            "4. SURFACE PREPARATION FOR PLASTERING",
            "   a) Clean blockwork surface, remove dust and loose particles",
            "   b) Wet the surface thoroughly 24 hours before plastering",
            "   c) Apply bonding agent if specified",
            "   d) Fix plaster beads at corners and edges",
            "",
            "5. PLASTER APPLICATION",
            "   a) Apply first coat (base coat) 12mm thick in one layer",
            "   b) Scratch surface to provide key for finish coat",
            "   c) Cure base coat for minimum 7 days",
            "   d) Apply finish coat 6mm thick, achieving smooth surface",
            "   e) Use straight edge to check surface flatness",
            "   f) Ensure surface tolerance within ±3mm over 2m length",
            "",
            "6. CURING AND PROTECTION",
            "   a) Keep plastered surface damp for 7 days minimum",
            "   b) Protect from direct sunlight and wind",
            "   c) Avoid water splashing after initial set",
            "   d) Prevent impact or damage during curing period",
            "",
        ])
    
    procedures.extend([
        f"{len([p for p in procedures if p and p[0].isdigit()]) + 1}. FINAL INSPECTION AND HANDOVER",
        "   a) Conduct visual inspection for cracks, undulations, or defects",
        "   b) Check dimensional compliance using measuring tape and level",
        "   c) Verify all openings are as per approved drawings",
        "   d) Obtain consultant approval before proceeding to next stage",
        "   e) Document completion with photographs",
        "   f) Submit as-built drawings if deviations occurred",
    ])
    
    return procedures


def generate_smart_method_statement(boq_path: Path, project_details_path: Path, output_path: Path) -> Path:
    """
    Generate comprehensive Method Statement with smart field mapping.
    
    Args:
        boq_path: Path to BOQ document
        project_details_path: Path to project details document
        output_path: Path where Method Statement should be saved
        
    Returns:
        Path: Path to generated Method Statement
    """
    # Read input documents
    boq_text = read_docx_text(boq_path)
    project_text = read_docx_text(project_details_path)
    
    # Parse documents
    boq_data = parse_boq_smart(boq_text)
    project_data = parse_project_details_smart(project_text)
    
    # Generate procedures
    procedures = generate_work_procedures_smart(boq_data["scope"], boq_data["materials"])
    
    # Try to use python-docx for better formatting
    docx = safe_import_docx()
    if docx:
        return _create_method_statement_docx(boq_data, project_data, procedures, output_path)
    else:
        return _create_method_statement_txt(boq_data, project_data, procedures, output_path)


def _create_method_statement_docx(boq_data, project_data, procedures, output_path):
    """Create Method Statement as DOCX with proper formatting"""
    docx = safe_import_docx()
    doc = docx.Document()
    
    # Title
    title = doc.add_heading("METHOD STATEMENT", 0)
    title.alignment = 1  # Center
    
    doc.add_heading("Blockwork and Plastering Works", 1)
    
    # Project Information
    doc.add_heading("1. PROJECT INFORMATION", 2)
    if project_data.get("project_name"):
        doc.add_paragraph(f"Project Name: {project_data['project_name']}")
    if project_data.get("project_number"):
        doc.add_paragraph(f"Project Number: {project_data['project_number']}")
    if project_data.get("client"):
        doc.add_paragraph(f"Client: {project_data['client']}")
    if project_data.get("consultant"):
        doc.add_paragraph(f"Consultant: {project_data['consultant']}")
    if project_data.get("contractor"):
        doc.add_paragraph(f"Contractor: {project_data['contractor']}")
    
    # Scope
    doc.add_heading("2. SCOPE OF WORK", 2)
    for item in boq_data["scope"]:
        doc.add_paragraph(item, style='List Bullet')
    
    # References
    doc.add_heading("3. REFERENCES", 2)
    for ref in boq_data["references"]:
        doc.add_paragraph(ref, style='List Bullet')
    
    # Materials
    doc.add_heading("4. MATERIALS AND EQUIPMENT", 2)
    doc.add_heading("4.1 Materials", 3)
    for material in boq_data["materials"][:15]:  # Top 15 materials
        doc.add_paragraph(material, style='List Bullet')
    
    if boq_data["equipment"]:
        doc.add_heading("4.2 Equipment", 3)
        for eq in boq_data["equipment"][:10]:
            doc.add_paragraph(eq, style='List Bullet')
    
    # Work Procedures
    doc.add_heading("5. WORK PROCEDURE", 2)
    for proc in procedures:
        if proc.strip():
            if proc[0].isdigit() or proc.strip().startswith(")"):
                # Main step or sub-step
                doc.add_paragraph(proc)
            else:
                # Sub-sub-step or note
                doc.add_paragraph(proc)
    
    # Safety and Quality
    doc.add_heading("6. SAFETY AND QUALITY REQUIREMENTS", 2)
    safety_items = [
        "All workers must wear appropriate PPE (helmet, safety boots, gloves)",
        "Scaffolding must be inspected and approved before use",
        "Material handling equipment must be in good condition",
        "First aid facilities must be available on site",
        "Emergency evacuation procedures must be communicated to all workers",
    ]
    for item in safety_items:
        doc.add_paragraph(item, style='List Bullet')
    
    doc.add_heading("7. QUALITY CONTROL", 2)
    qc_items = [
        "Material testing certificates to be verified before use",
        "Mortar cube testing at specified intervals",
        "Dimensional checks at each stage",
        "Visual inspection for defects",
        "Consultant inspection and approval at hold points",
    ]
    for item in qc_items:
        doc.add_paragraph(item, style='List Bullet')
    
    # Save document
    doc.save(str(output_path))
    return output_path


def _create_method_statement_txt(boq_data, project_data, procedures, output_path):
    """Create Method Statement as TXT (fallback)"""
    content = [
        "=" * 80,
        "METHOD STATEMENT",
        "Blockwork and Plastering Works",
        "=" * 80,
        "",
        "1. PROJECT INFORMATION",
        "-" * 80,
    ]
    
    if project_data.get("project_name"):
        content.append(f"Project Name: {project_data['project_name']}")
    if project_data.get("client"):
        content.append(f"Client: {project_data['client']}")
    
    content.extend([
        "",
        "2. SCOPE OF WORK",
        "-" * 80,
    ])
    content.extend([f"• {item}" for item in boq_data["scope"]])
    
    content.extend([
        "",
        "3. REFERENCES",
        "-" * 80,
    ])
    content.extend([f"• {ref}" for ref in boq_data["references"]])
    
    content.extend([
        "",
        "4. MATERIALS",
        "-" * 80,
    ])
    content.extend([f"• {mat}" for mat in boq_data["materials"][:15]])
    
    content.extend([
        "",
        "5. WORK PROCEDURE",
        "-" * 80,
    ])
    content.extend(procedures)
    
    txt_path = output_path.with_suffix(".txt")
    txt_path.write_text("\n".join(content), encoding="utf-8")
    return txt_path
