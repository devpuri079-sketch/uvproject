from datetime import date

import pytest

from uvproject.application import (
    BusinessRuleError,
    create_archive_payload,
    process,
)
from uvproject.models import InputValidationError, MasterConfig, UserInput


def make_input(
    case_code: str = "abc123", priority: str = "normal"
) -> UserInput:
    return UserInput.create("山田太郎", case_code, "2026-12-06", priority)


def make_master(threshold: int = 100) -> MasterConfig:
    return MasterConfig.create("dev", "prj", threshold)


def test_process_normalizes_data_and_creates_summary() -> None:
    record = process(make_input(), make_master())

    assert record.management_id == "PRJ-DEV-ABC123-20261206"
    assert record.status_label == "通常対応"
    assert "山田太郎" in record.summary
    assert "通常対応" in record.summary


def test_process_allows_urgent_at_minimum_threshold() -> None:
    record = process(make_input(priority="urgent"), make_master(threshold=50))

    assert record.status_label == "至急対応"


def test_process_rejects_urgent_below_threshold() -> None:
    with pytest.raises(BusinessRuleError, match="しきい値"):
        process(make_input(priority="urgent"), make_master(threshold=49))


def test_process_rejects_forbidden_case_prefix_case_insensitively() -> None:
    with pytest.raises(BusinessRuleError, match="禁止プレフィックス"):
        process(make_input(case_code="test001"), make_master())


def test_archive_payload_contains_input_master_and_result() -> None:
    user_input = make_input()
    master = make_master()
    record = process(user_input, master)

    payload = create_archive_payload(user_input, master, record)

    assert payload["input"]["target_date"] == "2026-12-06"
    assert payload["master"]["threshold"] == 100
    assert payload["result"]["management_id"] == record.management_id


@pytest.mark.parametrize(
    ("case_code", "target_date", "priority"),
    [
        ("bad-code!", "2026-12-06", "normal"),
        ("ABC123", "2026-02-30", "normal"),
        ("ABC123", "2026-12-06", "invalid"),
    ],
)
def test_user_input_rejects_invalid_values(
    case_code: str, target_date: str, priority: str
) -> None:
    with pytest.raises(InputValidationError):
        UserInput.create("担当者", case_code, target_date, priority)


def test_user_input_parses_date() -> None:
    assert make_input().target_date == date(2026, 12, 6)
