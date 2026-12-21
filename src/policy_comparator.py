import pandas as pd

from schemas import PolicyRule

from replay_engine import (
    load_incidents,
    evaluate_policy,
    summarize_results
)

def validate_comparison(old_rule, new_rule):

    for rule in (old_rule, new_rule):

        if any(
            value is None
            for value in rule.model_dump().values()
        ):
            raise ValueError(
                "Incomplete policy requires human review."
            )

    if old_rule.incident_type != new_rule.incident_type:

        raise ValueError(
            "Both policies must target the same incident type."
        )

    if old_rule.attribute != new_rule.attribute:

        raise ValueError(
            "Both policies must evaluate the same attribute."
        )

    if old_rule.unit != new_rule.unit:

        raise ValueError(
            "Both policies must use the same unit."
        )


def classify_transition(row):

    old_status = row["old_status"]

    new_status = row["new_status"]

    if "unknown" in (old_status, new_status):

        return "unknown_impact"

    if old_status == "compliant":

        if new_status == "violation":

            return "newly_noncompliant"

        return "remains_compliant"

    if old_status == "violation":

        if new_status == "compliant":

            return "newly_compliant"

        return "remains_noncompliant"

    raise ValueError("Unexpected compliance status.")

def compare_policies(df, old_rule, new_rule):

    validate_comparison(old_rule, new_rule)

    old_results = evaluate_policy(df, old_rule)

    new_results = evaluate_policy(df, new_rule)

    old_summary = summarize_results(old_results)

    new_summary = summarize_results(new_results)

    old_results = old_results.rename(
        columns={
            "compliance_status": "old_status"
        }
    )

    new_results = new_results.rename(
        columns={
            "compliance_status": "new_status"
        }
    )

    comparison = old_results.merge(

        new_results[
            ["incident_id", "new_status"]
        ],

        on="incident_id",

        how="inner",

        validate="one_to_one"
    )

    if comparison.empty:

        comparison["transition"] = pd.Series(
            dtype="str"
        )

    else:

        comparison["transition"] = comparison.apply(
            classify_transition,
            axis=1
        )

    return comparison, old_summary, new_summary

def generate_impact_summary(
    comparison,
    old_summary,
    new_summary
):

    transition_counts = (
        comparison["transition"].value_counts()
    )

    old_rate = old_summary["compliance_rate"]

    new_rate = new_summary["compliance_rate"]

    if old_rate is not None and new_rate is not None:

        compliance_change = new_rate - old_rate

    else:

        compliance_change = None

    paired = comparison[
        comparison["transition"] != "unknown_impact"
    ]

    paired_count = len(paired)

    if paired_count > 0:

        paired_old_rate = (
            (paired["old_status"] == "compliant").mean()
            * 100
        )

        paired_new_rate = (
            (paired["new_status"] == "compliant").mean()
            * 100
        )

        paired_change = paired_new_rate - paired_old_rate

    else:

        paired_change = None

    return {

        "total_incidents": len(comparison),

        "old_compliance_rate": old_rate,

        "new_compliance_rate": new_rate,

        "compliance_change_pp": compliance_change,

        "old_coverage_rate": old_summary["coverage_rate"],

        "new_coverage_rate": new_summary["coverage_rate"],

        "paired_evaluable_incidents": paired_count,

        "paired_compliance_change_pp": paired_change,

        "newly_noncompliant": int(
            transition_counts.get(
                "newly_noncompliant", 0
            )
        ),

        "newly_compliant": int(
            transition_counts.get(
                "newly_compliant", 0
            )
        ),

        "remains_compliant": int(
            transition_counts.get(
                "remains_compliant", 0
            )
        ),

        "remains_noncompliant": int(
            transition_counts.get(
                "remains_noncompliant", 0
            )
        ),

        "unknown_impact": int(
            transition_counts.get(
                "unknown_impact", 0
            )
        )
    }

if __name__ == "__main__":

    df = load_incidents()

    old_rule = PolicyRule(

        incident_type="high",

        attribute="resolution_time",

        operator="<=",

        threshold=2880,

        unit="minutes"
    )

    new_rule = PolicyRule(

        incident_type="high",

        attribute="resolution_time",

        operator="<=",

        threshold=1440,

        unit="minutes"
    )

    comparison, old_summary, new_summary = (
        compare_policies(
            df,
            old_rule,
            new_rule
        )
    )

    impact = generate_impact_summary(
        comparison,
        old_summary,
        new_summary
    )

    print("\nOLD POLICY")
    print(old_rule.model_dump_json(indent=4))

    print("\nNEW POLICY")
    print(new_rule.model_dump_json(indent=4))

    print("\nPOLICY IMPACT SUMMARY")

    for key, value in impact.items():

        if isinstance(value, float):

            print(f"{key}: {value:.2f}")

        else:

            print(f"{key}: {value}")

    print("\nNEWLY NONCOMPLIANT INCIDENTS")

    affected = comparison[
        comparison["transition"]
        == "newly_noncompliant"
    ]

    print(
        affected[
            [
                "incident_id",
                "impact",
                "resolution_time",
                "old_status",
                "new_status",
                "transition"
            ]
        ].head(10).to_string(index=False)
    )