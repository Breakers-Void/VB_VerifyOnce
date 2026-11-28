def evaluate_scheme(citizen, scheme):
    """
    Evaluate simple configurable rules.

    This produces a preliminary result only. It must not be treated as an
    official approval or rejection; every result requires officer review.
    """
    checks = []
    missing_fields = []
    failed_fields = []

    for field, rule in scheme.get("rules", {}).items():
        value = citizen.get(field)

        if value is None:
            missing_fields.append(field)
            checks.append({
                "field": field,
                "status": "missing",
                "message": f"{field} information is missing.",
            })
            continue

        operator = rule.get("operator")
        expected = rule.get("value")

        try:
            if operator == "equals":
                passed = value == expected
            elif operator == "less_than":
                passed = value < expected
            elif operator == "less_than_or_equal":
                passed = value <= expected
            elif operator == "greater_than":
                passed = value > expected
            elif operator == "greater_than_or_equal":
                passed = value >= expected
            elif operator == "in":
                passed = value in expected
            else:
                checks.append({
                    "field": field,
                    "status": "invalid_rule",
                    "message": f"Unsupported rule operator for {field}.",
                })
                continue
        except (TypeError, ValueError):
            checks.append({
                "field": field,
                "status": "needs_review",
                "message": f"{field} could not be compared safely.",
            })
            missing_fields.append(field)
            continue

        if not passed:
            failed_fields.append(field)

        checks.append({
            "field": field,
            "status": "passed" if passed else "failed",
            "message": (
                f"{field} requirement satisfied."
                if passed else f"{field} requirement not satisfied."
            ),
        })

    has_invalid_rule = any(
        item["status"] in {"invalid_rule", "needs_review"} for item in checks
    )

    if has_invalid_rule or missing_fields:
        status = "needs_review"
    elif failed_fields:
        status = "not_eligible"
    else:
        status = "preliminary_eligible"

    return {
        "scheme": scheme.get("name", "Unknown Scheme"),
        "status": status,
        "checks": checks,
        "missing_fields": sorted(set(missing_fields)),
        "failed_fields": failed_fields,
        "requires_officer_review": True,
    }
