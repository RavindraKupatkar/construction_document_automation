# End-to-End AI Pipeline (WIR → NCR → Notification)

```mermaid
flowchart TD
    A[Scan WIR] --> B[OCR + Handwriting Extraction]
    B --> C{Rejected?}
    C -- Yes --> D[Generate NCR]
    D --> E[Notify Engineer]
    E --> F[Update Dashboard]
    C -- No --> G[Continue Normal WIR Processing]
```

Steps:
- Scan and upload WIR image.
- OCR extracts typed fields; handwriting OCR extracts remarks.
- Rule checks for rejection keywords (e.g., "Cold joint").
- Auto-generate NCR document.
- Notify responsible engineer (email/dashboard); persist status offline.
- Update dashboard with NCR tracking; sync when online.