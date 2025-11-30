"""
Editors that fill the provided template documents in-place.

RFI/NCR: .doc templates edited via Microsoft Word COM (pywin32).
Method Statement: .docx template edited via python-docx.
"""

from pathlib import Path
from typing import Dict, Any, List

from .utils import get_paths, safe_import_docx, sanitize_text


def _try_import_win32():
    try:
        import win32com.client  # type: ignore
        import pythoncom  # type: ignore
        return win32com.client, pythoncom
    except Exception:
        return None, None


def _compose_rfi_content(project_name: str, query: str) -> List[str]:
    return [
        f"Project: {project_name}",
        "Request for Information (RFI)",
        "Query:",
        query,
        "References:",
        "Drawing A-305, Section B-B",
    ]


def _compose_ncr_content(project_name: str, ncr_no: str, date: str, location: str, description: str) -> List[str]:
    return [
        f"Project: {project_name}",
        f"NCR No: {ncr_no}",
        f"Date: {date}",
        f"Location: {location}",
        "Description:",
        description,
        "Proposed Corrective Action:",
        "Rectify cold joint: chip, clean, apply bonding agent, and re-cast patch.",
    ]


def fill_rfi_doc(typed: Dict[str, str], query: str) -> Path:
    """Fill RFI .doc template using Word COM. Returns output path."""
    paths = get_paths()
    win32, pythoncom = _try_import_win32()
    rfi_template = paths["root_dir"] / "ASB documents" / "Test 1 . Request for Information RFI.doc"
    out_path = paths["output_dir"] / "Filled_RFI.doc"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    project_name = sanitize_text(typed.get("Project", "Project"))
    content_lines = _compose_rfi_content(project_name, query)

    if win32 is None:
        # Fallback: copy the template and prepend content text via binary-safe append
        out_path.write_bytes(rfi_template.read_bytes())
        # Store a sidecar text summary
        (out_path.with_suffix(".txt")).write_text("\n".join(content_lines), encoding="utf-8")
        return out_path

    pythoncom.CoInitialize()
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    doc = word.Documents.Open(str(rfi_template))
    try:
        # Insert content at top of document to avoid disturbing formatting elsewhere
        rng = doc.Range(0,0)
        rng.InsertAfter("\r\n".join(content_lines) + "\r\n\r\n")
        doc.SaveAs(str(out_path))
    finally:
        doc.Close(False)
        word.Quit()
        pythoncom.CoUninitialize()
    return out_path


def fill_ncr_doc(typed: Dict[str, str], description: str) -> Path:
    """Fill NCR .doc template using Word COM. Returns output path."""
    paths = get_paths()
    win32, pythoncom = _try_import_win32()
    ncr_template = paths["root_dir"] / "ASB documents" / "Test 7. Non-Conformance Report (NCR).doc"
    out_path = paths["output_dir"] / "Filled_NCR.doc"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    project_name = sanitize_text(typed.get("Project", "Project"))
    ncr_no = sanitize_text(typed.get("WIR No", "NCR-001"))
    date = sanitize_text(typed.get("Date", ""))
    location = "Slab edge" if "slab" in description.lower() else "Site"
    content_lines = _compose_ncr_content(project_name, ncr_no, date, location, description)

    if win32 is None:
        out_path.write_bytes(ncr_template.read_bytes())
        (out_path.with_suffix(".txt")).write_text("\n".join(content_lines), encoding="utf-8")
        return out_path

    pythoncom.CoInitialize()
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    doc = word.Documents.Open(str(ncr_template))
    try:
        rng = doc.Range(0,0)
        rng.InsertAfter("\r\n".join(content_lines) + "\r\n\r\n")
        doc.SaveAs(str(out_path))
    finally:
        doc.Close(False)
        word.Quit()
        pythoncom.CoUninitialize()
    return out_path


def fill_method_statement_doc(scope_lines: List[str], references: List[str], materials: List[str], procedures: List[str]) -> Path:
    """Fill Method Statement .docx template via python-docx. Returns output path."""
    paths = get_paths()
    docx = safe_import_docx()
    ms_template = paths["root_dir"] / "ASB documents" / "Test 3. Method Statement MS.docx"
    out_path = paths["output_dir"] / "Filled_Method_Statement.docx"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if docx is None:
        # Fallback: copy template and write sidecar text
        out_path.write_bytes(ms_template.read_bytes())
        sidecar = out_path.with_suffix(".txt")
        lines = ["Scope:"] + scope_lines + ["", "References:"] + references + ["", "Materials:"] + materials + ["", "Work Procedure:"] + procedures
        sidecar.write_text("\n".join(lines), encoding="utf-8")
        return out_path

    d = docx.Document(str(ms_template))

    def _append_section(heading_text: str, lines: List[str]):
        # Append section with a bold heading line to avoid style dependency
        p = d.add_paragraph()
        r = p.add_run(heading_text)
        r.bold = True
        for l in lines:
            d.add_paragraph(l)

    _append_section("Scope", scope_lines)
    _append_section("References", references)
    _append_section("Materials", materials)
    _append_section("Work Procedure", procedures)

    d.save(str(out_path))
    return out_path


# === In-place editors (save to the original template path) ===
def _fill_labels_tables_word(doc, label_map: Dict[str, str]):
    """Attempt to populate values next to label keys in tables and paragraphs."""
    # Tables: write into adjacent cell if label matches
    try:
        for tbl in doc.Tables:
            # Rows is 1-based in COM
            for r in range(1, tbl.Rows.Count + 1):
                row = tbl.Rows.Item(r)
                # Cells is 1-based
                for c in range(1, row.Cells.Count):
                    label = row.Cells.Item(c).Range.Text.strip().lower().replace('\r', '').replace('\x07', '')
                    for key, val in label_map.items():
                        if key.lower() in label:
                            row.Cells.Item(c + 1).Range.Text = val
    except Exception:
        pass

    # Paragraph labels: append value after the label on the same line
    try:
        selection = doc.Application.Selection
        for key, val in label_map.items():
            selection.HomeKey(Unit=6)  # wdStory
            find = selection.Find
            find.Text = key
            find.Forward = True
            find.Wrap = 1  # wdFindContinue
            while find.Execute():
                # Move to end of the current paragraph and insert value
                selection.MoveRight(Unit=12, Count=1)  # wdCharacter
                selection.TypeText(" " + val)
    except Exception:
        pass


def fill_rfi_doc_inplace(typed: Dict[str, str], query: str) -> Path:
    paths = get_paths()
    win32, pythoncom = _try_import_win32()
    rfi_template = paths["root_dir"] / "ASB documents" / "Test 1 . Request for Information RFI.doc"
    if win32 is None:
        raise RuntimeError("Microsoft Word COM automation (pywin32) is required to edit .doc in place.")

    project_name = sanitize_text(typed.get("Project", "Project"))
    label_map = {
        "Project": project_name,
        "Query": query,
        "References": "Drawing A-305, Section B-B",
    }

    pythoncom.CoInitialize()
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    doc = word.Documents.Open(str(rfi_template))
    try:
        _fill_labels_tables_word(doc, label_map)
        doc.Save()
    finally:
        doc.Close(False)
        word.Quit()
        pythoncom.CoUninitialize()
    return rfi_template


def fill_ncr_doc_inplace(typed: Dict[str, str], description: str) -> Path:
    paths = get_paths()
    win32, pythoncom = _try_import_win32()
    ncr_template = paths["root_dir"] / "ASB documents" / "Test 7. Non-Conformance Report (NCR).doc"
    if win32 is None:
        raise RuntimeError("Microsoft Word COM automation (pywin32) is required to edit .doc in place.")

    project_name = sanitize_text(typed.get("Project", "Project"))
    ncr_no = sanitize_text(typed.get("WIR No", "NCR-001"))
    date = sanitize_text(typed.get("Date", ""))
    location = "Slab edge" if "slab" in description.lower() else "Site"
    label_map = {
        "Project": project_name,
        "NCR": ncr_no,
        "Date": date,
        "Location": location,
        "Description": description,
        "Proposed Corrective Action": "Rectify cold joint: chip, clean, apply bonding agent, and re-cast patch.",
    }

    pythoncom.CoInitialize()
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    doc = word.Documents.Open(str(ncr_template))
    try:
        _fill_labels_tables_word(doc, label_map)
        doc.Save()
    finally:
        doc.Close(False)
        word.Quit()
        pythoncom.CoUninitialize()
    return ncr_template


def fill_method_statement_doc_inplace(scope_lines: List[str], references: List[str], materials: List[str], procedures: List[str]) -> Path:
    paths = get_paths()
    docx = safe_import_docx()
    ms_template = paths["root_dir"] / "ASB documents" / "Test 3. Method Statement MS.docx"
    if docx is None:
        raise RuntimeError("python-docx is required to edit the Method Statement template in place.")

    d = docx.Document(str(ms_template))

    def insert_after_heading(heading_text: str, lines: List[str]):
        idx = None
        for i, p in enumerate(d.paragraphs):
            if heading_text.lower() in (p.text or "").lower():
                idx = i
                break
        if idx is None:
            # Append at end
            p = d.add_paragraph()
            r = p.add_run(heading_text)
            r.bold = True
            for l in lines:
                d.add_paragraph(l)
            return
        # Insert lines right after the heading paragraph
        # Insert before the paragraph following the heading so content appears after heading
        insert_anchor = d.paragraphs[min(idx + 1, len(d.paragraphs) - 1)]
        for l in lines[::-1]:
            insert_anchor.insert_paragraph_before(l)

    insert_after_heading("Scope", scope_lines)
    insert_after_heading("References", references)
    insert_after_heading("Materials", materials)
    insert_after_heading("Work Procedure", procedures)

    d.save(str(ms_template))
    return ms_template