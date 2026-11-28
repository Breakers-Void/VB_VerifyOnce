from rules.rules_engine import evaluate_scheme


def main():
    citizen = {
        "age": 20,
        "annual_income": 150000,
        "state": "Delhi",
    }

    scheme = {
        "name": "Demo Scholarship",
        "rules": {
            "age": {
                "operator": "greater_than_or_equal",
                "value": 18,
            },
            "annual_income": {
                "operator": "less_than_or_equal",
                "value": 200000,
            },
            "state": {
                "operator": "equals",
                "value": "Delhi",
            },
        },
    }

    print(evaluate_scheme(citizen, scheme))


if __name__ == "__main__":
    main()
