
from pydantic import BaseModel, Field


class LeverDiscoveryRequest(BaseModel):
    sites: list[str] = Field(min_length=1, max_length=20)

    # Optional mapping of Lever site slug to company display name.
    company_names: dict[str, str] = Field(default_factory=dict)
