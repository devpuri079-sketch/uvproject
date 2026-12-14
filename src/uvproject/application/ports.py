"""Interfaces for application-layer persistence dependencies."""

from pathlib import Path
from typing import Protocol

from uvproject.schemas.data import ArchivePayload, MasterConfig


class MasterConfigRepository(Protocol):
    def load(self) -> MasterConfig: ...


class ArchiveRepository(Protocol):
    def save(self, payload: ArchivePayload) -> Path: ...
