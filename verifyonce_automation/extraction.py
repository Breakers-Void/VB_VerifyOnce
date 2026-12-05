"""Deterministic candidate-field extraction from untrusted OCR text."""
from __future__ import annotations

import re
from typing import Any

FIELD_NAMES = ("full_name", "age", "annual_income", "state", "document_type")
LABELS = {
    "full_name": r"(?:full\s*name|name)",
    "age": r"age",
    "annual_income": r"(?:annual\s+income|yearly\s+income|income)",
    "state": r"state",
    "document_type": r"(?:document\s*type|document)",
}


def _field(value: Any = None, status: str = "missing", raw_value: str | None = None) -> dict:
    return {"value": value, "status": status, "confidence": None, "raw_value": raw_value}


def extract_candidate_fields(raw_text: str, document_type: str | None = None) -> dict:
    """Extract labelled fields; conflicts are uncertain and absent values stay missing."""
    if not isinstance(raw_text, str):
        raise TypeError("raw_text must be a string")
    fields = {name: _field() for name in FIELD_NAMES}
    for field_name, label_pattern in LABELS.items():
        matches = re.findall(rf"(?im)^\s*{label_pattern}\s*[:=-]\s*(.*?)\s*$", raw_text)
        matches = [match.strip() for match in matches if match.strip()]
        if not matches:
            continue
        normalized = {re.sub(r"\s+", " ", item).casefold() for item in matches}
        if len(normalized) > 1:
            fields[field_name] = _field(status="uncertain", raw_value=" | ".join(matches))
        else:
            fields[field_name] = _field(matches[0], "found", matches[0])

    if document_type:
        supplied = document_type.strip()
        if fields["document_type"]["status"] == "missing":
            fields["document_type"] = _field(supplied, "found", supplied)
        elif str(fields["document_type"]["value"]).casefold() != supplied.casefold():
            existing = fields["document_type"]["value"]
            fields["document_type"] = _field(
                status="uncertain", raw_value=f"{existing} | {supplied}"
            )
    return fields
