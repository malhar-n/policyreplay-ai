from llm_client import extract_policy

from replay_engine import load_incidents

from policy_comparator import (
    validate_comparison,
    compare_policies,
    generate_impact_summary
)

from pydantic import ValidationError

from google.genai import errors

def approve_policy(rule, label):

    print(f"\n{label} EXTRACTED RULE")

    print(rule.model_dump_json(indent=4))

    if any(
        value is None
        for value in rule.model_dump().values()
    ):

        print("Incomplete policy. Human review required.")

        return False

    approval = input(
        "\nIs the extracted rule correct? (y/n): "
    ).strip().lower()

    return approval == "y"

def main():

    print("=" * 60)
    print("POLICYREPLAY AI")
    print("Operational Change Impact Simulator")
    print("=" * 60)

    old_policy = input(
        "\nEnter the existing policy:\n"
    ).strip()

    new_policy = input(
        "\nEnter the proposed policy:\n"
    ).strip()

    if not old_policy or not new_policy:

        print("Both policies are required.")

        return

    print("\nExtracting existing policy...")

    old_rule = extract_policy(old_policy)

    if not approve_policy(old_rule, "OLD"):

        print("Old policy not approved. Simulation stopped.")

        return

    print("\nExtracting proposed policy...")

    new_rule = extract_policy(new_policy)

    if not approve_policy(new_rule, "NEW"):

        print("New policy not approved. Simulation stopped.")

        return

    validate_comparison(old_rule, new_rule)

    print("\nLoading historical incidents...")

    df = load_incidents()

    print(f"Loaded {len(df)} historical incidents.")

    print("\nRunning policy impact simulation...")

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

    print("\n" + "=" * 60)

    print("POLICY IMPACT REPORT")

    print("=" * 60)

    for key, value in impact.items():

        label = key.replace("_", " ").title()

        if isinstance(value, float):

            print(f"{label}: {value:.2f}")

        else:

            print(f"{label}: {value}")

    print("\nNEWLY NONCOMPLIANT INCIDENTS")

    affected = comparison[
        comparison["transition"]
        == "newly_noncompliant"
    ]

    if affected.empty:

        print("No newly noncompliant incidents identified.")

    else:

        print(
            affected[
                [
                    "incident_id",
                    "impact",
                    old_rule.attribute,
                    "old_status",
                    "new_status"
                ]
            ].head(10).to_string(index=False)
        )

    print("\nSimulation completed successfully.")

if __name__ == "__main__":

    try:

        main()

    except ValidationError as e:

        print("\nPolicy validation failed:")
        print(e)

    except errors.APIError as e:

        print("\nGemini API error:")
        print(e)

    except ValueError as e:

        print("\nSimulation error:")
        print(e)

    except FileNotFoundError:

        print("\nProcessed dataset not found.")
        print("Run feature_engineering.py first.")

    except KeyboardInterrupt:

        print("\nSimulation cancelled.")