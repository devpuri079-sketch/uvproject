import json
from pathlib import Path

import pytest

from uvproject import errors
from uvproject.constants import settings
from uvproject.infrastructure.json_repository import JsonDataRepository
from uvproject.schemas.data import ArchivePayload, ConsoleInput, MasterConfig, ProcessedRecord


def make_repository(root: Path, config_path: Path) -> JsonDataRepository:
    return JsonDataRepository(
        config_path,
        root / "temporary",
        root / "archive",
    )


def make_payload() -> ArchivePayload:
    return ArchivePayload(
        input=ConsoleInput(
            operator="山田太郎",
            case_code="abc123",
            target_date="2026-12-06",
            priority="normal",
        ),
        master=MasterConfig(
            department_code="DEV",
            id_prefix="PRJ",
            threshold=100,
        ),
        result=ProcessedRecord(
            management_id="PRJ-DEV-ABC123-20261206",
            summary="通常対応",
            status_label="通常対応",
        ),
    )


def test_repository_loads_master_configuration(tmp_path: Path) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_text(
        json.dumps(
            {"department_code": "DEV", "id_prefix": "PRJ", "threshold": 100}
        ),
        encoding="utf-8",
    )

    master = make_repository(tmp_path, config_path).load()

    assert master.department_code == "DEV"
    assert master.threshold == settings.DEFAULT_THRESHOLD


def test_repository_reports_missing_configuration(tmp_path: Path) -> None:
    repository = make_repository(tmp_path, tmp_path / "missing.json")

    with pytest.raises(errors.ConfigurationError, match="見つかりません"):
        repository.load()


def test_repository_reports_invalid_configuration(tmp_path: Path) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_text("invalid", encoding="utf-8")

    with pytest.raises(errors.ConfigurationError, match="内容が不正"):
        make_repository(tmp_path, config_path).load()


def test_repository_moves_json_archive_to_destination(tmp_path: Path) -> None:
    repository = make_repository(tmp_path, tmp_path / "master.json")

    archive_path = repository.save(make_payload())

    assert archive_path == tmp_path / "archive" / "PRJ-DEV-ABC123-20261206.json"
    assert json.loads(archive_path.read_text(encoding="utf-8"))["result"][
        "management_id"
    ] == "PRJ-DEV-ABC123-20261206"
    assert list((tmp_path / "temporary").iterdir()) == []


def test_repository_reports_archive_failure(tmp_path: Path) -> None:
    blocked_output = tmp_path / "not-a-directory"
    blocked_output.write_text("file", encoding="utf-8")
    repository = JsonDataRepository(
        tmp_path / "master.json",
        tmp_path / "temporary",
        blocked_output / "archive",
    )

    with pytest.raises(errors.ArchiveError, match="保存できません"):
        repository.save(make_payload())
