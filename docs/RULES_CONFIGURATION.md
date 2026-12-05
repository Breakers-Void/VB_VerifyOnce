# Scheme Rules Configuration

Rules are data, not Flask route logic. A scheme must contain a non-empty `rules` object.

```json
{
  "name": "Demo Scholarship",
  "rules": {
    "age": {
      "operator": "greater_than_or_equal",
      "value": 18,
      "message": "Applicant age meets the demo minimum."
    },
    "annual_income": {
      "operator": "less_than_or_equal",
      "value": 200000
    },
    "state": {
      "operator": "in",
      "value": ["Delhi", "Uttar Pradesh"]
    }
  }
}
```

## Supported operators

| Operator | Meaning | Expected value |
|---|---|---|
| `equals` | Exact equality | JSON scalar |
| `in` | Actual value is in allowed values | JSON array |
| `greater_than` | Actual > expected | Comparable number |
| `greater_than_or_equal` | Actual >= expected | Comparable number |
| `less_than` | Actual < expected | Comparable number |
| `less_than_or_equal` | Actual <= expected | Comparable number |

Unknown operators and unsafe comparisons produce `needs_review`; malformed top-level scheme objects raise `SchemeConfigurationError`.

## Outcomes

- `preliminary_eligible`: all configured rules passed using valid supplied candidate data.
- `not_eligible`: at least one clear rule failed and no required data/rule issue needs review.
- `needs_review`: required fields are missing, invalid, uncertain, or rules cannot safely be evaluated.

All outcomes are preliminary and require officer review. A `not_eligible` result from this prototype is not a final rejection.
