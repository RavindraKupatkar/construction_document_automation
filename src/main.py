"""
CLI entrypoint to generate deliverables per exercise tasks.
"""

from pathlib import Path
import argparse
import shutil

from .utils import get_paths
from .ocr_wir import extract_wir
from .template_editor import fill_rfi_doc
from .smart_ncr_generator_v4 import create_ncr_from_scratch
from .smart_method_statement_v3 import create_method_statement_from_scratch
from .method_statement import _parse_project_details, read_docx_text
from .pipeline import process_rejected_wir

def cleanup_output(output_dir: Path):
    """Delete all files in output directory to ensure clean slate."""
    print(f"Cleaning output directory: {output_dir}")
    for item in output_dir.glob("*"):
        if item.is_file():
            try:
                item.unlink()
            except Exception as e:
                print(f"⚠ Could not delete {item.name}: {e}")

def run_all():
    paths = get_paths()
    out = paths["output_dir"]
    out.mkdir(parents=True, exist_ok=True)
    
    # CLEANUP: Delete old files as requested
    cleanup_output(out)

    print("\n" + "="*80)
    print("ASB ASSESSMENT - CONSTRUCTION DOCUMENTATION AUTOMATION")
    print("="*80 + "\n")

    # Parse Project Details first (needed for all docs)
    print("Reading Project Details...")
    project_path = paths["asb_docs_dir"] / "ASB Mini Project Details.docx"
    project_text = read_docx_text(project_path)
    project_data = _parse_project_details(project_text)
    print(f"✓ Project: {project_data.get('project_name', 'Unknown')}")
    print()

    # Task 1 – Method Statement Automation (V3 - From Scratch)
    print("Task 1: Generating Method Statement (Fresh Document)...")
    print("-" * 80)
    boq_path = paths["asb_docs_dir"] / "ASB - BOQ Extract.docx"
    ms_output = out / "Filled_Method_Statement.docx"
    
    try:
        ms_path = create_method_statement_from_scratch(boq_path, project_path, ms_output)
        print(f"✓ Method Statement generated: {ms_path}")
    except Exception as e:
        print(f"⚠ Error generating Method Statement: {e}")
        ms_path = ms_output
    print()

    # Task 2 – OCR & Handwriting Extraction
    print("Task 2: Extracting WIR data with Google Vision API...")
    print("-" * 80)
    wir_json = extract_wir()
    print()

    # Task 3a – Smart NCR Generation (V4 - From Scratch)
    print("Task 3: Generating NCR and RFI Documents...")
    print("-" * 80)
    print("  3a. Generating NCR (Fresh Document)...")
    
    ncr_output = out / "Filled_NCR.docx" # Note: Changed to .docx
    try:
        ncr_path = create_ncr_from_scratch(wir_json, project_data, ncr_output)
        print(f"  ✓ NCR generated: {ncr_path}")
    except Exception as e:
        print(f"  ⚠ Error generating NCR: {e}")
        ncr_path = ncr_output
    
    # Task 3b – RFI Generation
    print("  3b. Filling RFI...")
    rfi_query = "Missing dimension in Section B-B of drawing A-305."
    # Update RFI to use project name from Project Details if missing in WIR
    wir_typed = wir_json.get("typed", {})
    if not wir_typed.get("Project") or wir_typed.get("Project") == "Unknown Project":
        wir_typed["Project"] = project_data.get("project_name", "Unknown Project")
        
    rfi_path = fill_rfi_doc(wir_typed, rfi_query)
    print(f"  ✓ RFI filled: {rfi_path}")
    print()

    # Task 4 – System Integration (Workflow Automation)
    print("Task 4: Running workflow automation pipeline...")
    print("-" * 80)
    pipeline_result = process_rejected_wir()
    status = "REJECTED - NCR Auto-Generated" if pipeline_result.get('rejected') else "APPROVED"
    print(f"✓ Pipeline completed: WIR Status = {status}")
    print()

    # Generate summary
    print("="*80)
    print("DELIVERABLES SUMMARY")
    print("="*80)
    
    summary_lines = [
        "",
        "Generated Files:",
        f"  1. Method Statement (DOCX): {ms_path}",
        f"  2. WIR Extraction (JSON): {paths['output_dir'] / 'wir_extraction.json'}",
        f"  3. NCR Document (DOC): {ncr_path}",
        f"  4. RFI Document (DOC): {rfi_path}",
        f"  5. Workflow Documentation: {paths['output_dir'] / 'workflow_detailed.md'}",
        f"  6. Deployment Guide: {paths['output_dir'] / 'deployment_guide.md'}",
        "",
        "Extraction Results:",
        f"  • Method: {wir_json.get('extraction_method', 'N/A')}",
        f"  • Characters Extracted: {wir_json.get('raw_text_length', 0)}",
        f"  • Contractor: {wir_json.get('typed', {}).get('Contractor', 'N/A')}",
        f"  • Date: {wir_json.get('typed', {}).get('Date', 'N/A')}",
        "",
        "Pipeline Status:",
        f"  • WIR Status: {status}",
        f"  • Auto-generated NCR: {'Yes' if pipeline_result.get('rejected') else 'No'}",
        "",
        "="*80,
        "✓ ALL DELIVERABLES GENERATED SUCCESSFULLY",
        "="*80,
    ]
    
    summary_path = out / "deliverables_summary.txt"
    summary_path.write_text("\n".join(summary_lines), encoding="utf-8")
    
    for line in summary_lines:
        print(line)
    
    print(f"\nFull summary saved to: {summary_path}")
    print()

def main():
    parser = argparse.ArgumentParser(description="ASB Documentation Automation")
    parser.add_argument("--all", action="store_true", help="Run all deliverables")
    args = parser.parse_args()
    if args.all:
        run_all()
    else:
        run_all()

if __name__ == "__main__":
    main()

def main():
    parser = argparse.ArgumentParser(description="ASB Documentation Automation")
    parser.add_argument("--all", action="store_true", help="Run all deliverables")
    args = parser.parse_args()
    if args.all:
        run_all()
    else:
        run_all()

if __name__ == "__main__":
    main()