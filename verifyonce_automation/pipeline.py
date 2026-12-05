"""Framework-independent orchestration for document-to-preliminary-decision automation."""
from __future__ import annotations

from .extraction import extract_candidate_fields
from .ocr import extract_document_text
from .rules import evaluate_scheme
from .validation import validate_candidate_fields


def _assemble_result(ocr: dict, raw_text: str, document_type: str | None, scheme_definition: dict) -> dict:
    extracted = extract_candidate_fields(raw_text, document_type=document_type)
    validation = validate_candidate_fields(extracted)
    decision = evaluate_scheme(validation["fields"], scheme_definition)

    status = decision["status"]
    warnings = list(ocr.get("warnings", [])) + list(validation["warnings"])
    reasons = list(decision["reasons"])
    if not raw_text.strip():
        status = "needs_review"
        warnings.append("No OCR text was available; manual review is required.")
        reasons.append("No readable text was extracted from the sample document.")

    missing = sorted(set(validation["missing_fields"] + decision["missing_fields"]))
    return {
        "status": status,
        "preliminary": True,
        "requires_officer_review": True,
        "ocr": ocr,
        "raw_ocr_text": raw_text,
        "extracted_fields": validation["fields"],
        "missing_fields": missing,
        "invalid_fields": validation["invalid_fields"],
        "uncertain_fields": validation["uncertain_fields"],
        "warnings": warnings,
        "rule_results": decision["rule_results"],
        "reasons": reasons,
        "decision_type": "preliminary_automation_result",
    }


def process_document(file_or_image, document_type: str | None, scheme_definition: dict) -> dict:
    """Process an uploaded image into a JSON-serializable preliminary result.

    Supported inputs: image path, binary file-like object, or PIL Image.
    Supported image formats: PNG, JPEG, TIFF, BMP, WEBP.
    """
    ocr = extract_document_text(file_or_image)
    return _assemble_result(ocr, ocr["text"], document_type, scheme_definition)


def process_text(raw_text: str, document_type: str | None, scheme_definition: dict) -> dict:
    """Run extraction, validation and rules on OCR text (useful for tests/adapters)."""
    if not isinstance(raw_text, str):
        raise TypeError("raw_text must be a string")
    ocr = {
        "text": raw_text,
        "engine": "provided_text",
        "language": None,
        "image_format": None,
        "warnings": ["Input text is unverified and is not proof of document authenticity."],
    }
    return _assemble_result(ocr, raw_text, document_type, scheme_definition)
