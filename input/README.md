# Templates Directory

This folder contains the document templates used by the WIR Document Automation System.

## Required Templates

Place the following templates in this directory:

### 1. NCR (Non-Conformance Report) Template
- **File name**: `ncr_template.docx` or `ncr_template.xlsx`
- **Purpose**: Template for generating Non-Conformance Reports
- **Required fields**: These will be automatically populated by the system

### 2. RFI (Request for Information) Template
- **File name**: `rfi_template.docx` or `rfi_template.xlsx`
- **Purpose**: Template for generating Request for Information documents
- **Required fields**: These will be automatically populated by the system

### 3. Method Statement Template
- **File name**: `method_statement_template.docx` or `method_statement_template.xlsx`
- **Purpose**: Template for generating Method Statement documents
- **Required fields**: These will be automatically populated by the system

## Template Format Guidelines

### For Word Documents (.docx):
- Use **{{field_name}}** syntax for placeholders
- Example: `{{project_name}}`, `{{issue_description}}`, `{{date}}`
- Maintain professional formatting (fonts, spacing, headers)
- Include company logo and branding

### For Excel Documents (.xlsx):
- Use **{{field_name}}** syntax in cells
- Keep formulas separate from template placeholders
- Use named ranges for complex data areas
- Lock formatting cells if needed

## Available Fields

The system can populate the following fields from the WIR image:

### Project Information:
- `{{project_name}}`
- `{{project_id}}`
- `{{project_location}}`
- `{{contractor_name}}`

### Inspection Details:
- `{{inspection_date}}`
- `{{inspector_name}}`
- `{{inspection_type}}`
- `{{inspection_location}}`

### Issues/Observations:
- `{{issue_description}}`
- `{{severity_level}}`
- `{{recommendation}}`
- `{{corrective_action}}`

### Additional Fields:
- `{{date_generated}}` (auto-filled with current date)
- `{{generated_by}}` (system user)
- `{{reference_number}}` (auto-generated)

## Template Management

1. **Adding New Templates**:
   - Place template file in this directory
   - Update the corresponding generator in `src/infrastructure/document_generators/`
   - Restart the API service

2. **Updating Existing Templates**:
   - Replace the template file
   - No code changes needed if placeholder names remain the same
   - Service will automatically use the new template

3. **Template Validation**:
   - Templates are validated on first use
   - Check logs at `logs/app.log` for validation errors
   - Ensure all placeholders match available fields

## Testing Templates

To test a template without processing a full WIR:

```bash
# From project root
python scripts/test_template.py --template input/ncr_template.docx
```

## Troubleshooting

**Issue**: Template not found
- **Solution**: Ensure filename matches exactly (case-sensitive on Linux)

**Issue**: Fields not populating
- **Solution**: Check placeholder syntax `{{field_name}}` with double curly braces

**Issue**: Formatting lost after generation
- **Solution**: Use styles instead of direct formatting in Word templates

## Need Help?

Check the main documentation:
- Architecture: `docs/architecture.md`
- Development Guide: `docs/development.md`
- API Documentation: http://localhost:8000/docs (when running)
