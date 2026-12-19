import os
from dotenv import load_dotenv
from google import genai
import json

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL")

client = genai.Client(api_key=api_key)

policy="Normal incidents must be escalated within 120 minutes "

prompt= f"""
You are an operational policy analyst.

Extract the following information from the given policy

1. incident_type
2. attribute
3. operator 
4. threshold
5. unit

Instructions:
- Return only valid JSON.
- Do not provide explanations.
- Use null for missing information.
- Do not invent any information.
- Use escalation_time as the attribute for escalation deadlines.
- Interpret "within" as <= operator.

Policy : {policy}
"""

response = client.interactions.create(
    model=model_name,
    input=prompt,
    store=False
)

raw_output = response.output_text.strip()

raw_output = raw_output.removeprefix("```json")
raw_output = raw_output.removeprefix("```")
raw_output = raw_output.removesuffix("```")
raw_output = raw_output.strip()

rule = json.loads(raw_output)

print("Extracted rule:", rule)
print("Data type:", type(rule))

print("Incident type:", rule["incident_type"])
print("Attribute:", rule["attribute"])
print("Operator:", rule["operator"])
print("Threshold:", rule["threshold"])
print("Unit:", rule["unit"])

if rule["threshold"] is None:
    print("Policy requires human review\n Numerical threshold is missing  ")

else:
    print("Policy is evaluable\n Expected threshold :",rule["threshold"])