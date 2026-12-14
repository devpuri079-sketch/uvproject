"""Argument parsing and interactive command-line input."""

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from uvproject import errors
from uvproject.application.ports import ArchiveRepository, MasterConfigRepository
from uvproject.application.service import ProcessBusinessData
from uvproject.constants import settings
from uvproject.schemas.data import ConsoleInput


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=settings.CLI_DESCRIPTION)
    parser.add_argument("--operator")
    parser.add_argument("--case-code")
    parser.add_argument("--target-date")
    parser.add_argument(
        "--priority",
        choices=(settings.PRIORITY_NORMAL, settings.PRIORITY_URGENT),
    )
    return parser


def _collect_input(args: argparse.Namespace) -> ConsoleInput:
    operator = args.operator
    if operator is None:
        operator = input(settings.PROMPT_OPERATOR)
    case_code = args.case_code
    if case_code is None:
        case_code = input(settings.PROMPT_CASE_CODE)
    target_date = args.target_date
    if target_date is None:
        target_date = input(settings.PROMPT_TARGET_DATE)
    priority = args.priority
    if priority is None:
        priority = input(settings.PROMPT_PRIORITY)
    return ConsoleInput(
        operator=operator,
        case_code=case_code,
        target_date=target_date,
        priority=priority,
    )


def main(
    master_repository: MasterConfigRepository,
    archive_repository: ArchiveRepository,
    argv: list[str] | None = None,
) -> int:
    args = _build_parser().parse_args(argv)
    try:
        console_input = _collect_input(args)
        result = ProcessBusinessData(
            master_repository,
            archive_repository,
        ).execute(console_input)
    except ValidationError as error:
        print(f"{settings.ERR_INPUT_INVALID} {error}", file=sys.stderr)
        return settings.EXIT_INPUT_ERROR
    except errors.BusinessRuleError as error:
        print(str(error), file=sys.stderr)
        return settings.EXIT_INPUT_ERROR
    except errors.ConfigurationError as error:
        print(str(error), file=sys.stderr)
        return settings.EXIT_INPUT_ERROR
    except errors.ArchiveError as error:
        print(str(error), file=sys.stderr)
        return settings.EXIT_ARCHIVE_ERROR
    except EOFError:
        print(settings.ERR_INPUT_INTERRUPTED, file=sys.stderr)
        return settings.EXIT_INPUT_ERROR

    print(Path(result.archive_path))
    print(result.record.summary)
    return settings.EXIT_SUCCESS
