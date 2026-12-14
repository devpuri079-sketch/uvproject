import pytest

from uvproject.application.service import GreetUser
from uvproject.constants import settings
from uvproject.presentation.cli import main


class StaticGreetingTemplate:
    def get_template(self) -> str:
        return "Hello, {name}!"


def test_cli_prints_greeting_from_argument(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(GreetUser(StaticGreetingTemplate()), ["--name", "Aki"])

    captured = capsys.readouterr()
    assert exit_code == settings.EXIT_SUCCESS
    assert captured.out.strip() == "Hello, Aki!"


def test_cli_reports_empty_name(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(GreetUser(StaticGreetingTemplate()), ["--name", " "])

    captured = capsys.readouterr()
    assert exit_code == settings.EXIT_INPUT_ERROR
    assert settings.ERR_INVALID_NAME in captured.err
