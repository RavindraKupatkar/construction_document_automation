"""
NCR generator.

Fills NCR template-equivalent fields in a new DOCX using WIR data and remark.
"""

from pathlib import Path
from typing import Dict, Any

from .utils import get_paths, safe_import_docx, sanitize_text

def generate_ncr(wir_data: Dict[str, Any] | None = None,
                 remark: str | None = None) -> Path:
    paths = get_paths()
    docx = safe_import_docx()
    out_path = paths["output_dir"] / "Filled_NCR.docx"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    typed = (wir_data or {}).get("typed", {}) if wir_data else {}
    project = sanitize_text(typed.get("Project", "Project"))
    wir_no = sanitize_text(typed.get("WIR No", "NCR-001"))
    date = sanitize_text(typed.get("Date", ""))
    issue = sanitize_text(remark or (wir_data or {}).get("handwritten_remark", ""))
    location = "Slab edge" if "slab" in issue.lower() else "Site"

    if docx is None:
        txt_path = out_path.with_suffix(".txt")
        content = [
            "Non-Conformance Report",
            f"Project: {project}",
            f"NCR No: {wir_no}",
            f"Date Identified: {date}",
            f"Location: {location}",
            "Description:",
            issue or "Non-conformance observed.",
            "Proposed Corrective Action:",
            "Rectify cold joint: chip, clean, apply bonding agent, re-cast patch.",
        ]
        txt_path.write_text("\n".join(content), encoding="utf-8")
        return txt_path

    d = docx.Document()
    d.add_heading("Non-Conformance Report (NCR)", level=1)
    d.add_paragraph(f"Project: {project}")
    d.add_paragraph(f"NCR No: {wir_no}")
    if date:
        d.add_paragraph(f"Date Identified: {date}")
    d.add_paragraph(f"Location: {location}")

    d.add_heading("Description of Non-Conformance", level=2)
    d.add_paragraph(issue or "Non-conformance observed.")

    d.add_heading("Proposed Corrective Action", level=2)
    d.add_paragraph("Rectify cold joint: chip, clean, apply bonding agent, and re-cast patch as per consultant instruction.")

    table = d.add_table(rows=2, cols=2)
    table.style = "Light List"
    table.cell(0,0).text = "Identified By"
    table.cell(0,1).text = "Site Engineer"
    table.cell(1,0).text = "Approved By"
    table.cell(1,1).text = "Consultant"

    d.save(str(out_path))
    return out_path