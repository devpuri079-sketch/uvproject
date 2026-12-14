"""Command-line input and output."""

import argparse
import sys

from pydantic import ValidationError

from uvproject.application.service import GreetUser
from uvproject.constants import settings
from uvproject.schemas.data import GreetingRequest


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=settings.CLI_DESCRIPTION)
    parser.add_argument("--name")
    return parser


def main(service: GreetUser, argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    name = args.name if args.name is not None else input(settings.PROMPT_NAME)
    try:
        response = service.execute(GreetingRequest(name=name))
    except ValidationError:
        print(settings.ERR_INVALID_NAME, file=sys.stderr)
        return settings.EXIT_INPUT_ERROR

    print(response.message)
    return settings.EXIT_SUCCESS
