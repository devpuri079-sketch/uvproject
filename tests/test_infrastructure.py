import json

import pytest

from uvproject.infrastructure import (
    ArchiveError,
    ConfigurationError,
    load_master_config,
    write_archive,
)


def test_load_master_config_reads_sample_shape(tmp_path) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_text(
        '{"department_code":"DEV","id_prefix":"PRJ","threshold":100}',
        encoding="utf-8",
    )

    config = load_master_config(config_path)

    assert config.department_code == "DEV"
    assert config.id_prefix == "PRJ"
    assert config.threshold == 100


def test_load_master_config_reports_missing_file(tmp_path) -> None:
    with pytest.raises(ConfigurationError, match="見つかりません"):
        load_master_config(tmp_path / "missing.json")


def test_load_master_config_reports_invalid_json(tmp_path) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_text("{", encoding="utf-8")

    with pytest.raises(ConfigurationError, match="JSON形式"):
        load_master_config(config_path)


def test_load_master_config_reports_invalid_encoding(tmp_path) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_bytes(b"\xff")

    with pytest.raises(ConfigurationError, match="UTF-8"):
        load_master_config(config_path)


def test_load_master_config_rejects_invalid_fields(tmp_path) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_text(
        '{"department_code":"DEV","id_prefix":"../x","threshold":100}',
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError, match="値が不正"):
        load_master_config(config_path)


def test_load_master_config_rejects_non_finite_threshold(tmp_path) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_text(
        '{"department_code":"DEV","id_prefix":"PRJ","threshold":NaN}',
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError, match="数値"):
        load_master_config(config_path)


def test_write_archive_creates_directory_and_json(tmp_path) -> None:
    output_dir = tmp_path / "nested" / "output"
    payload = {"result": {"management_id": "PRJ-DEV-ABC123-20261206"}}

    saved_path = write_archive(payload, output_dir, "result.json")

    assert saved_path.exists()
    assert json.loads(saved_path.read_text(encoding="utf-8")) == payload
    assert list(output_dir.glob("*.tmp")) == []


def test_write_archive_reports_write_failure(tmp_path) -> None:
    output_file = tmp_path / "not-a-directory"
    output_file.write_text("file", encoding="utf-8")

    with pytest.raises(ArchiveError, match="保存できません"):
        write_archive({}, output_file, "result.json")
