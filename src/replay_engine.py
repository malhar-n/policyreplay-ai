from pathlib import Path
import operator
import pandas as pd

from schemas import PolicyRule


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR / "data" / "processed" / "incidents.csv"
)


OPERATORS = {
    "<=": operator.le,
    "<": operator.lt,
    ">=": operator.ge,
    ">": operator.gt,
    "==": operator.eq
}

def load_incidents():

    df = pd.read_csv(DATA_PATH)

    return df

def evaluate_incident(incident, rule):

    value = incident[rule.attribute]

    if pd.isna(value):

        return "unknown"

    comparison = OPERATORS[rule.operator]

    if rule.attribute == "assignment_wait_time":

        if incident["incomplete_wait"]:

            if (
                rule.operator in ("<=", "<")
                and not comparison(value, rule.threshold)
            ):
                return "violation"

            return "unknown"

    if comparison(value, rule.threshold):

        return "compliant"

    return "violation"

def evaluate_policy(df, rule):

    if any(
        value is None
        for value in rule.model_dump().values()
    ):
        raise ValueError(
            "Incomplete policy requires human review."
        )

    if rule.incident_type == "all":

        applicable = df.copy()

    else:

        applicable = df[
            df["impact"] == rule.incident_type
        ].copy()

    if applicable.empty:

        applicable["compliance_status"] = pd.Series(
            dtype="str"
        )

        return applicable

    applicable["compliance_status"] = applicable.apply(
        lambda incident: evaluate_incident(
            incident, rule
        ),
        axis=1
    )

    return applicable

def summarize_results(results):

    total = len(results)

    compliant = (
        results["compliance_status"] == "compliant"
    ).sum()

    violations = (
        results["compliance_status"] == "violation"
    ).sum()

    unknown = (
        results["compliance_status"] == "unknown"
    ).sum()

    evaluable = compliant + violations

    compliance_rate = (
        compliant / evaluable * 100
        if evaluable > 0 else None
    )

    coverage_rate = (
        evaluable / total * 100
        if total > 0 else None
    )

    return {
        "applicable_incidents": int(total),
        "compliant": int(compliant),
        "violations": int(violations),
        "unknown": int(unknown),
        "compliance_rate": compliance_rate,
        "coverage_rate": coverage_rate
    }


if __name__ == "__main__":

    df = load_incidents()

    rule = PolicyRule(
        incident_type="high",
        attribute="resolution_time",
        operator="<=",
        threshold=1440,
        unit="minutes"
    )

    results = evaluate_policy(df, rule)

    summary = summarize_results(results)

    print("\nPOLICY BEING EVALUATED")
    print(rule.model_dump_json(indent=4))

    print("\nPOLICY REPLAY RESULTS")

    for key, value in summary.items():

        if isinstance(value, float):

            print(f"{key}: {value:.2f}")

        else:

            print(f"{key}: {value}")

    print("\nSAMPLE INCIDENT RESULTS")

    print(results[
        [
            "incident_id",
            "impact",
            "resolution_time",
            "compliance_status"
        ]
    ].head(10).to_string())