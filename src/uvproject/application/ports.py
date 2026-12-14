"""Interfaces for application-layer dependencies."""

from typing import Protocol


class GreetingTemplatePort(Protocol):
    def get_template(self) -> str: ...
