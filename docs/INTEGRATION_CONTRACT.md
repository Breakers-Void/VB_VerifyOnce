# Backend Integration Contract

This module deliberately has no Flask or Supabase imports.

## Public functions

```python
from verifyonce_automation import process_document, process_text

process_document(file_or_image, document_type, scheme_definition) -> dict
process_text(raw_text, document_type, scheme_definition) -> dict
```

### `process_document`

- `file_or_image`: filesystem path, binary file-like object (e.g. Flask `FileStorage.stream`), or `PIL.Image.Image`
- `document_type`: optional document type supplied by the caller; treated as candidate metadata, not verified truth
- `scheme_definition`: JSON-compatible scheme dictionary with a non-empty `rules` mapping
- returns: JSON-serializable dictionary
- raises: `ValueError` for unsupported/unreadable images, `OCRProcessingError` if Tesseract is unavailable/fails, `SchemeConfigurationError` for invalid top-level scheme configuration

Example Flask-side call (illustrative; route and auth remain backend-owned):

```python
result = process_document(
    file_or_image=uploaded_file.stream,
    document_type="Sample Income Certificate",
    scheme_definition=scheme_config,
)
```

### `process_text`

Same contract, except it receives an OCR text string and bypasses OCR. Useful for adapter tests and future OCR provider integrations.

## Response schema (stable v1)

```json
{
  "status": "preliminary_eligible | not_eligible | needs_review",
  "preliminary": true,
  "requires_officer_review": true,
  "ocr": {
    "text": "raw OCR text",
    "engine": "tesseract",
    "language": "eng",
    "image_format": "PNG",
    "warnings": []
  },
  "raw_ocr_text": "raw OCR text",
  "extracted_fields": {
    "age": {
      "value": 22,
      "status": "found",
      "confidence": null,
      "raw_value": "22"
    }
  },
  "missing_fields": [],
  "invalid_fields": [],
  "uncertain_fields": [],
  "warnings": [],
  "rule_results": [
    {
      "field": "age",
      "operator": "greater_than_or_equal",
      "expected": 18,
      "actual": 22,
      "result": "passed",
      "reason": "Applicant age meets the demo minimum."
    }
  ],
  "reasons": [],
  "decision_type": "preliminary_automation_result"
}
```

The example is abbreviated. `extracted_fields` always contains the supported field keys. Rule results contain `passed`, `failed`, `missing`, `needs_review`, or `invalid_rule`.

## Backend responsibilities

1. Authenticate the citizen and authorize access to the uploaded file.
2. Enforce upload size, extension, content-type, and ownership checks.
3. Convert PDFs to supported images if PDF support is required.
4. Call the automation function.
5. Persist the result and audit metadata in the backend/database layer.
6. Present the result as preliminary and route it to an officer.
7. Never treat OCR output as proof of authenticity or identity.

## Error handling

Catch `ValueError`, `OCRProcessingError`, and `SchemeConfigurationError` at the Flask boundary and map them to the backend's API error format. Do not return stack traces to end users.
