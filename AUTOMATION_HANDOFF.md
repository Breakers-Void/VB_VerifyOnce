# VerifyOnce Automation — Backend Handoff

## What is included

A standalone Python package for the Automation track. It owns OCR, candidate field extraction, normalization/validation, configurable scheme rules, and preliminary result generation. It intentionally contains no Flask or Supabase integration.

## Backend import

```python
from verifyonce_automation import process_document

result = process_document(
    file_or_image=uploaded_file.stream,
    document_type="Sample Income Certificate",
    scheme_definition=scheme_config,
)
```

The backend can also use `process_text(raw_text, document_type, scheme_definition)` when OCR has already been performed by another adapter.

## Function contract

- `process_document(file_or_image, document_type, scheme_definition) -> dict`
- `process_text(raw_text, document_type, scheme_definition) -> dict`
- `extract_document_text(file_or_image) -> dict`
- `extract_candidate_fields(raw_text, document_type=None) -> dict`
- `validate_candidate_fields(fields) -> dict`
- `evaluate_scheme(citizen_data, scheme_definition) -> dict`

All successful results are JSON-serializable. See `docs/INTEGRATION_CONTRACT.md` for the response schema and error handling.

## Install and verify

```bash
python -m pip install -r requirements.txt
python -m pytest -v
```

Install the Tesseract system executable separately for OCR. The full test suite in the packaging environment ran successfully: **27 passed**.

## Boundaries

The backend remains responsible for upload security, authentication, authorization, file storage, persistence, API routes, and officer review. OCR is not authenticity verification. Every outcome remains preliminary and requires officer review.
