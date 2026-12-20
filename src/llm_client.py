import os
from google.genai import errors
from dotenv import load_dotenv
from google import genai
from schemas import PolicyRule
from pydantic import ValidationError

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL")

client = genai.Client(api_key=api_key)


def extract_policy(policy):

    prompt = f"""
    You are an operational policy analyst.

    Extract the following information:

    1. incident_type
    2. attribute
    3. operator
    4. threshold
    5. unit

    Instructions:
    - Return only valid JSON.
    - Do not provide explanations.
    - Use null for missing information.
    - Do not invent information.
    - Use lowercase for incident_type.
    - Use escalation_time for escalation deadlines.
    - Interpret "within" as the <= operator.
    - If no numerical deadline is specified,
      set threshold, operator and unit to null.
    - Only extract incident escalation policies.
    - If the policy is outside the supported domain,
    return null for every field.
    - Never force an unsupported policy into a supported category.
    - If incident severity is unspecified, return null
    for incident_type.

    Policy: {policy}
    """

    response = client.interactions.create(
        model=model_name,
        input=prompt,
        store=False,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": PolicyRule.model_json_schema()
        }
    )

    rule = PolicyRule.model_validate_json(
        response.output_text
    )

    return rule

if __name__ == "__main__":

    policy = input("Enter policy: ")

    try:
        rule = extract_policy(policy)

        print(rule.model_dump_json(indent=4))

        if any(value is None
               for value in rule.model_dump().values()):

            print("Policy requires human review.")

        else:
            print("Policy structure validated.")
            print("Awaiting human approval.")

    except ValidationError as e:
        print("Policy validation failed.")
        print(e)

    except errors.APIError as e:
        print("Gemini API request failed.")
        print(e)

    print(PolicyRule.model_json_schema())