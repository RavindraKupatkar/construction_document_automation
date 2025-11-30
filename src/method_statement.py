"""
Method Statement generator using BOQ Extract and Mini Project Details.

Populates Scope, References, Materials, Work Procedure.
"""

from pathlib import Path
from typing import Dict, Any, List

from .utils import get_paths, safe_import_docx, read_docx_text, sanitize_text

def _parse_boq(text: str) -> Dict[str, Any]:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    # Very simple heuristics for blockwork & plastering materials
    materials = []
    for l in lines:
        if any(key in l.lower() for key in ["block", "plaster", "sand", "cement", "mortar", "steel", "mesh"]):
            materials.append(l)
    scope_lines = [l for l in lines if any(k in l.lower() for k in ["blockwork", "plaster"])][:5]
    return {
        "materials": materials[:12],
        "scope": scope_lines or ["Blockwork and plastering works as per BOQ and drawings."],
        "references": ["Project drawings", "BOQ extract", "Specifications"],
    }

def _parse_project_details(text: str) -> Dict[str, str]:
    pd = {
        "project_name": "",
        "project_number": "",
        "client": "",
        "consultant": "",
    }
    for l in text.splitlines():
        ll = l.lower()
        if "project" in ll and not pd["project_name"]:
            pd["project_name"] = sanitize_text(l)
        if "number" in ll and not pd["project_number"]:
            pd["project_number"] = sanitize_text(l)
        if "client" in ll and not pd["client"]:
            pd["client"] = sanitize_text(l)
        if "consultant" in ll and not pd["consultant"]:
            pd["consultant"] = sanitize_text(l)
    return pd

def generate_method_statement() -> Path:
    paths = get_paths()
    docx = safe_import_docx()
    out_path = paths["output_dir"] / "Filled_Method_Statement.docx"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Read inputs
    boq_text = read_docx_text(paths["asb_docs_dir"] / "ASB - BOQ Extract.docx")
    project_text = read_docx_text(paths["asb_docs_dir"] / "ASB Mini Project Details.docx")
    parsed_boq = _parse_boq(boq_text)
    project = _parse_project_details(project_text)

    if docx is None:
        # If python-docx not available, create a placeholder .txt
        txt_path = out_path.with_suffix(".txt")
        content = [
            f"Project: {project.get('project_name')}",
            "Method Statement - Blockwork & Plastering",
            "",
            "Scope:",
            *parsed_boq["scope"],
            "",
            "References:",
            *parsed_boq["references"],
            "",
            "Materials:",
            *parsed_boq["materials"],
            "",
            "Work Procedure:",
            "1. Preparation of substrate and setting out.",
            "2. Block laying with proper mortar joints.",
            "3. Curing and surface preparation for plaster.",
            "4. Application of base and finish coats of plaster.",
            "5. Final inspection and touch-ups.",
        ]
        txt_path.write_text("\n".join(content), encoding="utf-8")
        return txt_path

    # Build DOCX
    d = docx.Document()
    d.add_heading("Method Statement - Blockwork & Plastering", level=1)
    if project.get("project_name"):
        d.add_paragraph(f"Project: {project['project_name']}")
    if project.get("project_number"):
        d.add_paragraph(f"Project Number: {project['project_number']}")

    d.add_heading("Scope", level=2)
    for s in parsed_boq["scope"]:
        d.add_paragraph(s)

    d.add_heading("References", level=2)
    for r in parsed_boq["references"]:
        d.add_paragraph(r)

    d.add_heading("Materials", level=2)
    if parsed_boq["materials"]:
        for m in parsed_boq["materials"]:
            d.add_paragraph(m, style="List Bullet")
    else:
        d.add_paragraph("Refer to BOQ for materials list.")

    d.add_heading("Work Procedure", level=2)
    steps: List[str] = [
        "Preparation of substrate and setting out.",
        "Block laying with proper mortar joints.",
        "Curing and surface preparation for plaster.",
        "Application of base and finish coats of plaster.",
        "Final inspection and touch-ups.",
    ]
    for i, s in enumerate(steps, 1):
        d.add_paragraph(f"{i}. {s}")

    d.save(str(out_path))
    return out_path