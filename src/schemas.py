from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    model_validator
)

from typing import Literal


class PolicyRule(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    incident_type: Literal[
        "low", "medium", "high", "major", "all"
    ] | None

    attribute: Literal[
        "resolution_time",
        "assignment_wait_time",
        "group_change_count"
    ] | None

    operator: Literal[
        "<=", "<", ">=", ">", "=="
    ] | None

    threshold: int | float | None = Field(ge=0)

    unit: Literal[
        "minutes", "count"
    ] | None

    @model_validator(mode="after")
    def check_consistency(self):

        if self.threshold is None:

            if self.operator is not None or self.unit is not None:
                raise ValueError(
                    "Missing threshold requires null operator and unit."
                )

        else:

            if (
                self.operator is None
                or self.unit is None
                or self.attribute is None
            ):
                raise ValueError(
                    "Threshold requires attribute, operator and unit."
                )

        if self.attribute == "group_change_count":

            if self.unit not in ("count", None):
                raise ValueError(
                    "Group changes must use count."
                )

            if self.threshold is not None:
                if self.threshold != int(self.threshold):
                    raise ValueError(
                        "Group change threshold must be a whole number."
                    )

        if self.attribute in (
            "resolution_time",
            "assignment_wait_time"
        ):

            if self.unit not in ("minutes", None):
                raise ValueError(
                    "Time attributes must use minutes."
                )

        return self