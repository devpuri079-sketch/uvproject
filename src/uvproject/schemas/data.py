"""Pydantic models used across the application."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

from uvproject.constants import settings


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ConsoleInput(StrictModel):
    operator: str
    case_code: str = Field(pattern=settings.CASE_CODE_PATTERN)
    target_date: date
    priority: str

    @field_validator("operator")
    @classmethod
    def validate_operator(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError(settings.ERR_INPUT_INVALID)
        return normalized

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, value: str) -> str:
        if value not in (settings.PRIORITY_NORMAL, settings.PRIORITY_URGENT):
            raise ValueError(settings.ERR_INPUT_INVALID)
        return value


class MasterConfig(StrictModel):
    department_code: str = Field(pattern=settings.CASE_CODE_PATTERN)
    id_prefix: str = Field(pattern=settings.CASE_CODE_PATTERN)
    threshold: float = Field(allow_inf_nan=False)


class ProcessedRecord(StrictModel):
    management_id: str
    summary: str
    status_label: str


class ArchivePayload(StrictModel):
    input: ConsoleInput
    master: MasterConfig
    result: ProcessedRecord


class ProcessResult(StrictModel):
    record: ProcessedRecord
    archive_path: str
