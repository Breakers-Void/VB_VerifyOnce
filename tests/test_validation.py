from verifyonce_automation.validation import validate_candidate_fields


def test_normalizes_name_income_and_state():
    result = validate_candidate_fields({
        "full_name": "  rahul   sharma ",
        "annual_income": "₹1,50,000",
        "state": " uttar pradesh ",
    })["fields"]
    assert result["full_name"]["value"] == "Rahul Sharma"
    assert result["annual_income"]["value"] == 150000
    assert result["state"]["value"] == "Uttar Pradesh"


def test_invalid_age_income_and_state_are_flagged():
    result = validate_candidate_fields({"age": "250", "annual_income": "unknown", "state": "Atlantis"})
    assert {"age", "annual_income", "state"} <= set(result["invalid_fields"])


def test_fractional_age_is_invalid():
    result = validate_candidate_fields({"age": "18.5"})
    assert result["fields"]["age"]["status"] == "invalid"


def test_empty_and_absent_values_are_missing():
    result = validate_candidate_fields({"full_name": " ", "age": None})
    assert result["fields"]["full_name"]["status"] == "missing"
    assert result["fields"]["age"]["status"] == "missing"


def test_uncertain_status_is_preserved():
    result = validate_candidate_fields({"age": {"value": None, "status": "uncertain"}})
    assert result["fields"]["age"]["status"] == "uncertain"
