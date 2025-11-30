"""
Utility functions for file handling and safe imports for the ASB automation project.
"""

from pathlib import Path
import json

def get_paths():
    """Return common project paths.

    Returns:
        dict: keys: root_dir, project_dir, src_dir, asb_docs_dir, ocr_output_dir, output_dir
    """
    src_dir = Path(__file__).resolve().parent
    project_dir = src_dir.parent
    root_dir = project_dir.parent
    return {
        "root_dir": root_dir,
        "project_dir": project_dir,
        "src_dir": src_dir,
        "asb_docs_dir": root_dir / "ASB documents",
        "ocr_output_dir": root_dir / "OCR-output",
        "output_dir": project_dir / "output",
    }

def safe_import_docx():
    """Try importing python-docx, return module or None if unavailable."""
    try:
        import docx  # type: ignore
        return docx
    except Exception:
        return None

def read_docx_text(docx_path: Path) -> str:
    """Read all text from a DOCX file, return empty string if library missing or file not found."""
    docx = safe_import_docx()
    if docx is None or not docx_path.exists():
        return ""
    try:
        d = docx.Document(str(docx_path))
        paras = [p.text.strip() for p in d.paragraphs if p.text.strip()]
        return "\n".join(paras)
    except Exception:
        return ""

def write_json(data, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def sanitize_text(s: str) -> str:
    return " ".join((s or "").split())