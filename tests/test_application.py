from pathlib import Path

import pytest

from uvproject import errors
from uvproject.application.service import ProcessBusinessData
from uvproject.schemas.data import ArchivePayload, ConsoleInput, MasterConfig


class StaticMasterRepository:
    def __init__(self, master: MasterConfig) -> None:
        self.master = master

    def load(self) -> MasterConfig:
        return self.master


class CapturingArchiveRepository:
    def __init__(self) -> None:
        self.payload: ArchivePayload | None = None

    def save(self, payload: ArchivePayload) -> Path:
        self.payload = payload
        return Path("result.json")


def build_input(case_code: str = "abc123", priority: str = "normal") -> ConsoleInput:
    return ConsoleInput(
        operator="山田太郎",
        case_code=case_code,
        target_date="2026-12-06",
        priority=priority,
    )


def build_master(threshold: float = 100) -> MasterConfig:
    return MasterConfig(
        department_code="DEV",
        id_prefix="PRJ",
        threshold=threshold,
    )


def build_use_case(
    threshold: float = 100,
) -> tuple[ProcessBusinessData, CapturingArchiveRepository]:
    archive_repository = CapturingArchiveRepository()
    use_case = ProcessBusinessData(
        StaticMasterRepository(build_master(threshold)),
        archive_repository,
    )
    return use_case, archive_repository


def test_process_business_data_normalizes_and_archives() -> None:
    use_case, archive_repository = build_use_case()

    result = use_case.execute(build_input())

    assert result.record.management_id == "PRJ-DEV-ABC123-20261206"
    assert result.record.status_label == "通常対応"
    assert result.archive_path == "result.json"
    assert archive_repository.payload is not None
    assert archive_repository.payload.input.operator == "山田太郎"


def test_process_business_data_accepts_urgent_at_threshold() -> None:
    use_case, _ = build_use_case(threshold=50)

    result = use_case.execute(build_input(priority="urgent"))

    assert result.record.status_label == "至急対応"


def test_process_business_data_rejects_urgent_below_threshold() -> None:
    use_case, archive_repository = build_use_case(threshold=49)

    with pytest.raises(errors.BusinessRuleError, match="至急案件"):
        use_case.execute(build_input(priority="urgent"))

    assert archive_repository.payload is None


def test_process_business_data_rejects_forbidden_case_code() -> None:
    use_case, archive_repository = build_use_case()

    with pytest.raises(errors.BusinessRuleError, match="禁止プレフィックス"):
        use_case.execute(build_input(case_code="ng999"))

    assert archive_repository.payload is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("operator", " "),
        ("case_code", "BAD-CODE"),
        ("target_date", "2026-02-30"),
        ("priority", "later"),
    ],
)
def test_console_input_rejects_invalid_values(field: str, value: str) -> None:
    values = {
        "operator": "担当者",
        "case_code": "CASE1",
        "target_date": "2026-12-06",
        "priority": "normal",
    }
    values[field] = value

    with pytest.raises(ValueError):
        ConsoleInput(**values)
