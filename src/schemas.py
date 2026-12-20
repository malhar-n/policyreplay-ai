from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Literal


class PolicyRule(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    incident_type: Literal["critical", "normal"] | None

    attribute: Literal["escalation_time"] | None

    operator: Literal["<=", "<", ">=", ">"] | None

    threshold: int | None = Field(ge=0)

    unit: Literal["minutes"] | None

    @model_validator(mode="after")
    def check_consistency(self):

        if self.threshold is None:
            if self.operator is not None or self.unit is not None:
                raise ValueError(
                    "Missing threshold requires null operator and unit."
                )

        else:
            if self.operator is None or self.unit is None:
                raise ValueError(
                    "Numerical threshold requires operator and unit."
                )

        return self

if __name__ == "__main__":

    data = {
        "incident_type": "critical",
        "attribute": "escalation_time",
        "operator": "<=",
        "threshold": 30,
        "unit": "minutes"
    }

    rule = PolicyRule.model_validate(data)

    print(rule)
    print(type(rule))
    print(rule.threshold)