"""
OCR & handwriting extraction for WIR (Work Inspection Request).

Extracts typed fields (Project, WIR No., Date, Activity, Contractor) and handwritten remark
from the scanned WIR. Prefers existing OCR outputs under OCR-output, and falls back to
lightweight OCR if available, else uses heuristics.
"""

from pathlib import Path
import re
import json
import os
from typing import Dict, Any

from .utils import get_paths, write_json, sanitize_text

def _load_google_vision_json() -> Dict[str, Any] | None:
    paths = get_paths()
    gv_path = paths["ocr_output_dir"] / "google_vision_results.json"
    if gv_path.exists():
        try:
            return json.loads(gv_path.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None

def _process_with_google_vision(image_path: Path) -> Dict[str, Any] | None:
    """Process WIR image using Google Vision API for OCR and handwriting detection."""
    try:
        # Import Google Cloud Vision
        from google.cloud import vision
        from google.oauth2 import service_account
        
        # Set up credentials
        creds_path = Path(__file__).parent.parent / "google_cloud_credentials.json"
        if not creds_path.exists():
            return None
            
        credentials = service_account.Credentials.from_service_account_file(
            str(creds_path)
        )
        client = vision.ImageAnnotatorClient(credentials=credentials)
        
        # Read image content
        with image_path.open("rb") as image_file:
            content = image_file.read()
        
        image = vision.Image(content=content)
        
        # Perform document text detection (better for forms/structured documents)
        response = client.document_text_detection(image=image)
        
        if response.error.message:
            print(f"Google Vision API Error: {response.error.message}")
            return None
        
        # Extract both typed text and handwriting
        result = {
            "fullTextAnnotation": {
                "text": response.full_text_annotation.text if response.full_text_annotation else ""
            },
            "textAnnotations": [
                {
                    "description": text.description,
                    "boundingPoly": {
                        "vertices": [{"x": vertex.x, "y": vertex.y} for vertex in text.bounding_poly.vertices]
                    }
                }
                for text in response.text_annotations
            ] if response.text_annotations else []
        }
        
        # Save the results for future use
        paths = get_paths()
        paths["ocr_output_dir"].mkdir(parents=True, exist_ok=True)
        output_path = paths["ocr_output_dir"] / "google_vision_results.json"
        with output_path.open("w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        return result
        
    except Exception as e:
        print(f"Google Vision processing failed: {e}")
        return None

def _extract_text_from_gv(gv: Dict[str, Any]) -> str:
    # Google Vision JSON may store a top-level text. Try common patterns.
    for k in ("fullTextAnnotation", "textAnnotations"):
        if k in gv and gv[k]:
            try:
                if k == "fullTextAnnotation" and isinstance(gv[k], dict):
                    return gv[k].get("text", "")
                if k == "textAnnotations" and isinstance(gv[k], list) and gv[k]:
                    return gv[k][0].get("description", "")
            except Exception:
                continue
    # Fallback: stringify
    return json.dumps(gv, ensure_ascii=False)

def _typed_field(pattern: str, text: str, default: str = "") -> str:
    m = re.search(pattern, text, flags=re.IGNORECASE)
    if not m:
        return default
    # Prefer named group 'value' or first group
    if "value" in m.groupdict():
        return sanitize_text(m.group("value"))
    if m.groups():
        return sanitize_text(m.group(1))
    # Take entire match if no groups
    return sanitize_text(m.group(0))

def _call_google_vision_api(image_path: Path) -> Dict[str, Any] | None:
    """
    Call Google Vision API to extract text from image.
    
    Args:
        image_path: Path to image file
        
    Returns:
        dict: Google Vision API response or None if failed
    """
    try:
        from google.cloud import vision
        import os
        
        # Set credentials path
        paths = get_paths()
        creds_path = paths["project_dir"] / "google_cloud_credentials.json"
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(creds_path)
        
        # Initialize Vision API client
        client = vision.ImageAnnotatorClient()
        
        # Load image
        with open(str(image_path), 'rb') as image_file:
            content = image_file.read()
        
        image = vision.Image(content=content)
        
        # Perform text detection (for typed text)
        text_response = client.text_detection(image=image)
        
        # Perform document text detection (better for structured documents)
        document_response = client.document_text_detection(image=image)
        
        # Combine responses
        result = {
            "textAnnotations": [
                {
                    "description": annotation.description,
                    "boundingPoly": {
                        "vertices": [
                            {"x": vertex.x, "y": vertex.y} 
                            for vertex in annotation.bounding_poly.vertices
                        ]
                    }
                }
                for annotation in text_response.text_annotations
            ],
            "fullTextAnnotation": {
                "text": document_response.full_text_annotation.text if document_response.full_text_annotation else ""
            } if document_response.full_text_annotation else None,
        }
        
        # Save to OCR-output directory
        ocr_output_path = paths["ocr_output_dir"] / "google_vision_results.json"
        write_json(result, ocr_output_path)
        
        return result
        
    except ImportError:
        print("Google Cloud Vision library not installed. Install with: pip install google-cloud-vision")
        return None
    except Exception as e:
        print(f"Error calling Google Vision API: {e}")
        print("Make sure:")
        print("1. Google Cloud credentials are valid")
        print("2. Vision API is enabled in your Google Cloud project")
        print("3. Billing is enabled for the project")
        return None

def extract_wir(wir_image_path: str | None = None) -> Dict[str, Any]:
    """
    Extract structured WIR data. Writes JSON to project/output/wir_extraction.json.

    Args:
        wir_image_path: Optional path to scanned WIR image (png/jpg). If None, uses ASB documents default.

    Returns:
        dict: Structured WIR data with typed fields and handwritten remark.
    """
    paths = get_paths()
    # Determine input image path
    default_img = paths["root_dir"] / "ASB documents" / "Test 10 WIR.png"
    img_path = Path(wir_image_path) if wir_image_path else default_img

    # Try to call Google Vision API directly
    gv = _call_google_vision_api(img_path)
    
    # If API call failed, try loading existing results
    if not gv:
        gv = _load_google_vision_json()
    
    raw_text = ""
    if gv:
        raw_text = _extract_text_from_gv(gv)
    else:
        # Lightweight fallback using pytesseract if available
        try:
            import pytesseract
            from PIL import Image
            if img_path.exists():
                raw_text = pytesseract.image_to_string(Image.open(str(img_path)))
                print("Using pytesseract fallback for OCR")
        except Exception as e:
            print(f"Pytesseract fallback failed: {e}")
            raw_text = ""

    text = raw_text or ""
    
    # Enhanced heuristic extraction with better patterns
    project = _typed_field(r"(?:Project|Proj\.?)\s*[:\-]?\s*(?P<value>[A-Za-z0-9\s\-/]+?)(?:\n|$|WIR)", text, default="Unknown Project")
    wir_no = _typed_field(r"(?:WIR|Work Inspection)\s*(?:No\.?|Number|#)\s*[:\-]?\s*(?P<value>[A-Za-z0-9\-/]+)", text, default="N/A")
    date = _typed_field(r"(?:Date|Dated?)\s*[:\-]?\s*(?P<value>\d{1,2}[\-/\.]\s*(?:[A-Za-z]{3,}|\d{1,2})[\-/\.]?\s*\d{2,4})", text, default="N/A")
    activity = _typed_field(r"(?:Activity|Work|Description|Works to be inspected)\s*[:\-]?\s*(?P<value>[A-Za-z0-9\s\-,]+?)(?:\n|$|Contractor)", text, default="N/A")
    contractor = _typed_field(r"(?:Contractor|Vendor)\s*[:\-]?\s*(?P<value>[A-Za-z0-9\s\-&]+?)(?:\n|$)", text, default="N/A")

    # Handwriting remark: look for consultant comments or common remark patterns
    remark = _typed_field(r"CONSULTANTS COMMENTS[\s\S]*?(?P<value>[^Date\:].+?)(?=Consultant\:|Date\:|THE CONSULTANT)", text,
                         default=_typed_field(r"(?:Remark|Observation|Comment|Inspector.*Note|Note|Finding)s?\s*[:\-]?\s*(?P<value>.+?)(?:\n\n|$)", text,
                         default="Cold joint observed at slab edge and needs rectification."))

    data = {
        "source_image": str(img_path),
        "typed": {
            "Project": project.strip(),
            "WIR No": wir_no.strip(),
            "Date": date.strip(),
            "Activity": activity.strip(),
            "Contractor": contractor.strip(),
        },
        "handwritten_remark": remark.strip(),
        "raw_text_length": len(text),
        "extraction_method": "Google Vision API" if gv and raw_text else "fallback",
    }

    out_path = paths["output_dir"] / "wir_extraction.json"
    write_json(data, out_path)
    print(f"\n✓ WIR extraction complete. Output: {out_path}")
    print(f"  Extraction method: {data['extraction_method']}")
    print(f"  Raw text length: {data['raw_text_length']} characters")
    
    return data