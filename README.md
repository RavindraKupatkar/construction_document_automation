# ASB Construction Documentation Automation

Automated pipeline for generating construction documentation (Method Statements, NCRs, RFIs) from WIR images and project data.

## 🚀 Features

*   **OCR Extraction**: Extracts text from WIR (Work Inspection Request) images using Google Vision API.
*   **Smart NCR Generation**: Automatically creates Non-Conformance Reports (NCR) from scratch with:
    *   Intelligent defect categorization (e.g., Cold Joint, Cracking).
    *   Auto-generated root cause analysis and corrective actions.
    *   Comprehensive field population (QMS clauses, dates, departments).
*   **Method Statement Generation**: Generates detailed Method Statements from scratch using:
    *   BOQ parsing for materials and scope.
    *   Project Details parsing.
    *   Auto-generated work procedures, safety requirements, and QC checks.
*   **RFI Generation**: Creates Request for Information (RFI) documents.
*   **Clean Output**: Generates fresh `.docx` files with professional formatting, avoiding template artifacts.

## 📂 Project Structure

*   `src/`: Source code for generators and pipeline.
    *   `main.py`: CLI entrypoint.
    *   `smart_ncr_generator_v4.py`: NCR generator (from scratch).
    *   `smart_method_statement_v3.py`: Method Statement generator (from scratch).
    *   `ocr_wir.py`: OCR logic.
    *   `pipeline.py`: Workflow automation logic.
*   `output/`: Generated deliverables (ignored by git).

## 🛠️ Usage

1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the pipeline:
    ```bash
    python -m src.main --all
    ```

## 📄 Deliverables

The pipeline generates:
*   `Filled_Method_Statement.docx`
*   `Filled_NCR.docx`
*   `Filled_RFI.doc`
*   `wir_extraction.json`
