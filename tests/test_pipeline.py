import json
from verifyonce_automation.pipeline import process_text

DEMO_SCHEME = {
    "name": "Demo Scholarship",
    "rules": {
        "age": {"operator": "greater_than_or_equal", "value": 18},
        "annual_income": {"operator": "less_than_or_equal", "value": 200000},
        "state": {"operator": "equals", "value": "Delhi"},
    },
}


def test_complete_text_pipeline_returns_json_serializable_result():
    result = process_text(
        "Name: Rahul Sharma\nAge: 22\nAnnual Income: 150000\nState: Delhi",
        "Sample Income Certificate",
        DEMO_SCHEME,
    )
    json.dumps(result)
    assert result["status"] == "preliminary_eligible"
    assert result["preliminary"] is True
    assert result["requires_officer_review"] is True
    assert result["extracted_fields"]["full_name"]["value"] == "Rahul Sharma"


def test_missing_required_data_routes_to_review():
    result = process_text("Name: Rahul Sharma", "Sample Identity Certificate", DEMO_SCHEME)
    assert result["status"] == "needs_review"
    assert "age" in result["missing_fields"]


def test_empty_text_never_returns_eligible():
    result = process_text("", "Sample Document", DEMO_SCHEME)
    assert result["status"] == "needs_review"
    assert result["requires_officer_review"] is True


def test_every_outcome_is_preliminary_and_requires_review():
    for raw in (
        "Name: Rahul Sharma\nAge: 22\nAnnual Income: 100000\nState: Delhi",
        "Name: Rahul Sharma\nAge: 22\nAnnual Income: 900000\nState: Delhi",
        "Name: Rahul Sharma",
    ):
        result = process_text(raw, "Sample Document", DEMO_SCHEME)
        assert result["preliminary"] is True
        assert result["requires_officer_review"] is True
