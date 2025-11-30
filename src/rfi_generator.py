"""
RFI generator.

Creates an RFI document with query and references.
"""

from pathlib import Path
from typing import Dict, Any

from .utils import get_paths, safe_import_docx, sanitize_text

def generate_rfi(query: str,
                 context: Dict[str, Any] | None = None) -> Path:
    paths = get_paths()
    docx = safe_import_docx()
    out_path = paths["output_dir"] / "Filled_RFI.docx"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    subject = "Request for Information (RFI)"
    project_name = sanitize_text((context or {}).get("project_name", "Project"))

    if docx is None:
        txt_path = out_path.with_suffix(".txt")
        content = [
            subject,
            f"Project: {project_name}",
            "",
            "Query:",
            query,
            "",
            "References:",
            "Drawing A-305, Section B-B",
        ]
        txt_path.write_text("\n".join(content), encoding="utf-8")
        return txt_path

    d = docx.Document()
    d.add_heading(subject, level=1)
    d.add_paragraph(f"Project: {project_name}")
    d.add_heading("Query", level=2)
    d.add_paragraph(query)
    d.add_heading("References", level=2)
    d.add_paragraph("Drawing A-305, Section B-B")
    d.add_heading("Requested Response", level=2)
    d.add_paragraph("Please provide the missing dimension and any related clarifications.")

    d.save(str(out_path))
    return out_path