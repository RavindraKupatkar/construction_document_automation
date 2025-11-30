"""
Workflow automation pipeline for ASB documentation.

Steps when WIR is rejected:
- Extract WIR data
- Generate NCR
- Notify team (stub)
- Update dashboard (stub)
"""

from pathlib import Path
from typing import Dict, Any

from .utils import get_paths
from .ocr_wir import extract_wir
from .template_editor import fill_ncr_doc

def process_rejected_wir(wir_image_path: str | None = None) -> Dict[str, Any]:
    data = extract_wir(wir_image_path)
    remark = (data or {}).get("handwritten_remark", "")
    is_rejected = any(k in remark.lower() for k in ["reject", "cold joint", "non-conformance", "rectification"])

    result: Dict[str, Any] = {"rejected": bool(is_rejected), "wir": data}
    if is_rejected:
        typed = (data or {}).get("typed", {})
        desc = remark or "Non-conformance observed during inspection."
        ncr_path = fill_ncr_doc(typed, desc)
        result["ncr_path"] = str(ncr_path)
        # Notify via email/dashboard stubs
        result["notification"] = "Email queued to responsible engineer (stub)."
        result["dashboard_update"] = "Dashboard updated (stub)."
    return result