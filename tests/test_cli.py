from pathlib import Path

import pytest

from uvproject.constants import settings
from uvproject.presentation.cli import main
from uvproject.schemas.data import ArchivePayload, MasterConfig


class StaticRepository:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.saved_payload: ArchivePayload | None = None

    def load(self) -> MasterConfig:
        return MasterConfig(
            department_code="DEV",
            id_prefix="PRJ",
            threshold=100,
        )

    def save(self, payload: ArchivePayload) -> Path:
        self.saved_payload = payload
        return self.root / "result.json"


def test_cli_runs_from_arguments(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    repository = StaticRepository(tmp_path)

    exit_code = main(
        repository,
        repository,
        [
            "--operator",
            "山田太郎",
            "--case-code",
            "abc123",
            "--target-date",
            "2026-12-06",
            "--priority",
            "normal",
        ],
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "result.json" in captured.out
    assert repository.saved_payload is not None


def test_cli_displays_validation_error(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    repository = StaticRepository(tmp_path)

    exit_code = main(
        repository,
        repository,
        [
            "--operator",
            "山田太郎",
            "--case-code",
            "BAD-CODE",
            "--target-date",
            "2026-12-06",
            "--priority",
            "normal",
        ],
    )

    captured = capsys.readouterr()
    assert exit_code == settings.EXIT_INPUT_ERROR
    assert "入力値が不正です" in captured.err
    assert repository.saved_payload is None
