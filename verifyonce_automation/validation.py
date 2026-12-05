"""Normalization and conservative validation of extracted candidate fields."""
from __future__ import annotations

import re

FIELD_NAMES = ("full_name", "age", "annual_income", "state", "document_type")
INDIAN_STATES = {
    "andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh",
    "goa", "gujarat", "haryana", "himachal pradesh", "jharkhand", "karnataka",
    "kerala", "madhya pradesh", "maharashtra", "manipur", "meghalaya", "mizoram",
    "nagaland", "odisha", "punjab", "rajasthan", "sikkim", "tamil nadu",
    "telangana", "tripura", "uttar pradesh", "uttarakhand", "west bengal",
    "delhi", "jammu and kashmir", "ladakh", "puducherry", "chandigarh",
}


def _envelope(value=None, status="missing", confidence=None, raw_value=None, reason=None):
    item = {"value": value, "status": status, "confidence": confidence, "raw_value": raw_value}
    if reason:
        item["reason"] = reason
    return item


def validate_candidate_fields(fields: dict) -> dict:
    """Return normalized field envelopes and explicit missing/invalid/uncertain lists."""
    if not isinstance(fields, dict):
        raise TypeError("fields must be a dictionary")
    output = {}
    for key in FIELD_NAMES:
        source = fields.get(key)
        if source is None:
            output[key] = _envelope()
            continue
        if isinstance(source, dict) and "status" in source:
            status = source.get("status", "missing")
            raw = source.get("raw_value")
            value = source.get("value")
            confidence = source.get("confidence")
        else:
            status, raw, value, confidence = "found", str(source), source, None

        if status in {"missing", "uncertain", "invalid"}:
            output[key] = _envelope(
                None, status, confidence, raw,
                "Field requires manual review." if status != "missing" else None
            )
            continue
        if status != "found":
            output[key] = _envelope(None, "uncertain", confidence, raw, "Unknown extraction status.")
            continue

        raw_text = str(value if value is not None else raw or "").strip()
        if not raw_text:
            output[key] = _envelope()
        elif key == "full_name":
            normalized = re.sub(r"\s+", " ", raw_text).strip()
            if len(normalized) < 2 or not re.fullmatch(r"[A-Za-z][A-Za-z .'-]*", normalized):
                output[key] = _envelope(None, "invalid", confidence, raw_text, "Name format is not supported.")
            else:
                output[key] = _envelope(normalized.title(), "found", confidence, raw_text)
        elif key in {"age", "annual_income"}:
            cleaned = raw_text.replace(",", "").replace("₹", "").strip()
            if not re.fullmatch(r"\d+(?:\.\d+)?", cleaned):
                output[key] = _envelope(None, "invalid", confidence, raw_text, "Expected a non-negative whole number.")
                continue
            number = float(cleaned)
            if not number.is_integer():
                output[key] = _envelope(None, "invalid", confidence, raw_text, "Expected a whole number.")
                continue
            number = int(number)
            upper = 120 if key == "age" else 100_000_000
            if number < 0 or number > upper:
                output[key] = _envelope(None, "invalid", confidence, raw_text, f"{key} is outside the supported range.")
            else:
                output[key] = _envelope(number, "found", confidence, raw_text)
        elif key == "state":
            normalized = re.sub(r"\s+", " ", raw_text).strip().casefold()
            state = next((item for item in INDIAN_STATES if item == normalized), None)
            if state:
                output[key] = _envelope(state.title(), "found", confidence, raw_text)
            else:
                output[key] = _envelope(None, "invalid", confidence, raw_text, "State is not in the supported India demo list.")
        else:
            output[key] = _envelope(re.sub(r"\s+", " ", raw_text), "found", confidence, raw_text)

    missing = [key for key, item in output.items() if item["status"] == "missing"]
    invalid = [key for key, item in output.items() if item["status"] == "invalid"]
    uncertain = [key for key, item in output.items() if item["status"] == "uncertain"]
    return {
        "fields": output,
        "missing_fields": missing,
        "invalid_fields": invalid,
        "uncertain_fields": uncertain,
        "warnings": [
            "Extracted values are unverified candidate data; OCR does not establish document authenticity."
        ],
    }
