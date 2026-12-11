from pydantic import BaseModel, Field


class GreenhouseDiscoveryRequest(BaseModel):
    board_tokens: list[str] = Field(min_length=1, max_length=20)


class AshbyDiscoveryRequest(BaseModel):
    board_names: list[str] = Field(min_length=1, max_length=20)
    company_names: dict[str, str] = Field(default_factory=dict)


class DiscoveryResult(BaseModel):
    board_token: str
    fetched: int
    inserted: int
    updated: int
    skipped: int
    error: str | None = None


class UnifiedDiscoveryRequest(BaseModel):
    greenhouse_boards: list[str] = Field(default_factory=list, max_length=20)
    lever_sites: list[str] = Field(default_factory=list, max_length=20)
    ashby_boards: list[str] = Field(default_factory=list, max_length=20)
    company_names: dict[str, str] = Field(default_factory=dict)