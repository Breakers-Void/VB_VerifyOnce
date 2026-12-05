import pytest
from verifyonce_automation.extraction import extract_candidate_fields
from verifyonce_automation.validation import validate_candidate_fields


def test_extracts_expected_demo_fields():
    raw = "Name: Rahul Sharma\nAge: 22\nAnnual Income: ₹1,50,000\nState: Delhi\nDocument Type: Sample Income Certificate"
    validated = validate_candidate_fields(extract_candidate_fields(raw))["fields"]
    assert validated["full_name"]["value"] == "Rahul Sharma"
    assert validated["age"]["value"] == 22
    assert validated["annual_income"]["value"] == 150000
    assert validated["state"]["value"] == "Delhi"
    assert validated["document_type"]["status"] == "found"


def test_missing_fields_are_not_invented():
    fields = extract_candidate_fields("Name: Rahul Sharma")
    assert fields["age"]["status"] == "missing"
    assert validate_candidate_fields(fields)["fields"]["age"]["status"] == "missing"


def test_conflicting_duplicate_field_is_uncertain():
    fields = extract_candidate_fields("Age: 20\nAge: 21")
    assert fields["age"]["status"] == "uncertain"


def test_non_string_ocr_text_is_rejected():
    with pytest.raises(TypeError):
        extract_candidate_fields(None)


def test_document_type_conflict_is_uncertain():
    fields = extract_candidate_fields("Document Type: Income Certificate", "Identity Certificate")
    assert fields["document_type"]["status"] == "uncertain"
