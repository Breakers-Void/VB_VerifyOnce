import pytest
from verifyonce_automation.rules import evaluate_scheme, SchemeConfigurationError


def scheme(operator="less_than_or_equal", value=200000):
    return {"name": "Demo Scholarship", "rules": {
        "annual_income": {"operator": operator, "value": value, "message": "Income is within the demo limit."}
    }}


def test_rule_passes_as_preliminary_eligible():
    result = evaluate_scheme({"annual_income": 150000}, scheme())
    assert result["status"] == "preliminary_eligible"
    assert result["rule_results"][0]["result"] == "passed"
    assert result["requires_officer_review"] is True


def test_clear_rule_failure_is_not_eligible_with_reason():
    result = evaluate_scheme({"annual_income": 250000}, scheme())
    assert result["status"] == "not_eligible"
    assert result["failed_fields"] == ["annual_income"]
    assert result["reasons"]


def test_missing_required_field_needs_review():
    result = evaluate_scheme({}, scheme())
    assert result["status"] == "needs_review"
    assert result["missing_fields"] == ["annual_income"]


@pytest.mark.parametrize("field_status", ["invalid", "uncertain"])
def test_invalid_or_uncertain_field_needs_review(field_status):
    result = evaluate_scheme({"annual_income": {"value": None, "status": field_status}}, scheme())
    assert result["status"] == "needs_review"


def test_unknown_operator_is_safe_and_needs_review():
    result = evaluate_scheme({"annual_income": 100}, scheme("approximate", 200))
    assert result["status"] == "needs_review"
    assert result["rule_results"][0]["result"] == "invalid_rule"


def test_malformed_top_level_scheme_raises_documented_error():
    with pytest.raises(SchemeConfigurationError):
        evaluate_scheme({"age": 20}, {"name": "Broken", "rules": []})


def test_in_operator_uses_json_list():
    definition = {"rules": {"state": {"operator": "in", "value": ["Delhi", "Punjab"]}}}
    result = evaluate_scheme({"state": "Delhi"}, definition)
    assert result["status"] == "preliminary_eligible"


def test_all_outcomes_require_officer_review():
    for citizen in ({"annual_income": 1}, {"annual_income": 999999}, {}):
        assert evaluate_scheme(citizen, scheme())["requires_officer_review"] is True
