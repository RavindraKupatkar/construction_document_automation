"""Test script for WIR extraction."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from src.ocr_wir import extract_wir

if __name__ == "__main__":
    print("=" * 60)
    print("Testing WIR Extraction with Google Vision API")
    print("=" * 60)
    
    result = extract_wir()
    
    print("\n" + "=" * 60)
    print("Extraction Results:")
    print("=" * 60)
    print(f"\nTyped Fields:")
    for key, value in result["typed"].items():
        print(f"  {key}: {value}")
    
    print(f"\nHandwritten Remark:")
    print(f"  {result['handwritten_remark']}")
    
    print(f"\nExtraction Method: {result.get('extraction_method', 'N/A')}")
    print(f"Raw Text Length: {result['raw_text_length']} characters")
    print("\n" + "=" * 60)
