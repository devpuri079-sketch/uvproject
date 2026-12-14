"""Pydantic models exchanged between the application layers."""

from pydantic import BaseModel, field_validator

from uvproject.constants import settings


class GreetingRequest(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError(settings.ERR_INVALID_NAME)
        return normalized


class GreetingResponse(BaseModel):
    message: str
