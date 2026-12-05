"""Data-driven, explainable preliminary scheme rules engine."""
from __future__ import annotations

SUPPORTED_OPERATORS = {
    "equals", "in", "greater_than", "greater_than_or_equal", "less_than", "less_than_or_equal"
}


class SchemeConfigurationError(ValueError):
    """Raised when the top-level scheme configuration is malformed."""


def _unwrap(candidate):
    if isinstance(candidate, dict) and "status" in candidate:
        status = candidate.get("status", "uncertain")
        return (candidate.get("value"), status) if status == "found" else (None, status)
    return candidate, "found" if candidate is not None else "missing"


def _compare(actual, operator, expected):
    if operator == "equals":
        return actual == expected
    if operator == "in":
        if not isinstance(expected, list):
            raise ValueError("'in' operator requires a JSON list as its expected value.")
        return actual in expected
    if operator == "greater_than":
        return actual > expected
    if operator == "greater_than_or_equal":
        return actual >= expected
    if operator == "less_than":
        return actual < expected
    if operator == "less_than_or_equal":
        return actual <= expected
    raise ValueError(f"Unsupported operator: {operator}")


def evaluate_scheme(citizen_data: dict, scheme_definition: dict) -> dict:
    """Evaluate configured rules without ever making a final decision."""
    if not isinstance(citizen_data, dict):
        raise TypeError("citizen_data must be a dictionary")
    if not isinstance(scheme_definition, dict):
        raise SchemeConfigurationError("scheme_definition must be a dictionary")
    rules = scheme_definition.get("rules")
    if not isinstance(rules, dict) or not rules:
        raise SchemeConfigurationError("scheme_definition must contain a non-empty 'rules' dictionary")

    results, missing, review, failed, reasons = [], [], [], [], []
    for field, rule in rules.items():
        if not isinstance(rule, dict) or not {"operator", "value"} <= set(rule):
            message = f"Rule for {field} is malformed."
            results.append({"field": field, "operator": None, "expected": None, "actual": None,
                            "result": "invalid_rule", "reason": message})
            review.append(field)
            continue

        operator, expected = rule["operator"], rule["value"]
        actual, field_status = _unwrap(citizen_data.get(field))
        if operator not in SUPPORTED_OPERATORS:
            message = f"Unsupported operator '{operator}'."
            results.append({"field": field, "operator": operator, "expected": expected, "actual": None,
                            "result": "invalid_rule", "reason": message})
            review.append(field)
            continue
        if field_status != "found":
            outcome = "missing" if field_status == "missing" else "needs_review"
            message = f"{field} is {field_status} and cannot be evaluated."
            results.append({"field": field, "operator": operator, "expected": expected, "actual": None,
                            "result": outcome, "reason": message})
            (missing if outcome == "missing" else review).append(field)
            continue

        try:
            passed = _compare(actual, operator, expected)
        except (TypeError, ValueError):
            message = f"{field} could not be compared safely; check the scheme configuration and candidate value."
            results.append({"field": field, "operator": operator, "expected": expected, "actual": actual,
                            "result": "needs_review", "reason": message})
            review.append(field)
            continue

        outcome = "passed" if passed else "failed"
        message = rule.get("message") or (
            f"{field} satisfies the configured requirement." if passed
            else f"{field} does not satisfy the configured requirement."
        )
        results.append({"field": field, "operator": operator, "expected": expected,
                        "actual": actual, "result": outcome, "reason": message})
        if not passed:
            failed.append(field)
            reasons.append(message)

    if missing or review:
        status = "needs_review"
        if missing:
            reasons.append("Required information is missing: " + ", ".join(sorted(set(missing))) + ".")
        if review:
            reasons.append("Some information or scheme rules require review: " + ", ".join(sorted(set(review))) + ".")
    elif failed:
        status = "not_eligible"
        reasons.append("One or more configured rules were not satisfied by the supplied candidate data.")
    else:
        status = "preliminary_eligible"
        reasons.append("All configured scheme rules passed using the supplied candidate data.")

    reasons.append("This is a preliminary result only and requires officer review.")
    return {
        "scheme": scheme_definition.get("name", "Unnamed demo scheme"),
        "status": status,
        "requires_officer_review": True,
        "rule_results": results,
        "missing_fields": sorted(set(missing)),
        "review_fields": sorted(set(review)),
        "failed_fields": sorted(set(failed)),
        "reasons": reasons,
    }
