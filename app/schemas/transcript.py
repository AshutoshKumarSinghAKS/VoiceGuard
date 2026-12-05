
from typing import Literal

from pydantic import BaseModel, Field
from pydantic import BaseModel, Field, field_validator


class TranscriptTurn(BaseModel):
    speaker: Literal["agent", "customer"]
    text: str = Field(min_length=1, max_length=5000)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Transcript text cannot be empty")

        return value


class TranscriptRequest(BaseModel):
    agent_id: str = Field(min_length=1, max_length=100)
    call_id: str = Field(min_length=1, max_length=100)
    transcript: list[TranscriptTurn] = Field(
        min_length=1,
        max_length=1000,
    )

    @field_validator("agent_id", "call_id")
    @classmethod
    def validate_identifiers(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Identifier cannot be empty")

        return value





class FindingResponse(BaseModel):
    policy_id: str
    policy_name: str
    severity: str
    evidence: str
    turn_index: int


class TranscriptResponse(BaseModel):
    message: str
    call_id: str
    status: str
    turn_count: int
    violation_count: int
    result: str
    findings: list[FindingResponse] = Field(default_factory=list)
