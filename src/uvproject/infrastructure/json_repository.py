"""JSON-backed master configuration and archive repository."""

import json
import shutil
import tempfile
from pathlib import Path

from pydantic import ValidationError

from uvproject import errors
from uvproject.constants import settings
from uvproject.schemas.data import ArchivePayload, MasterConfig


class JsonDataRepository:
    def __init__(
        self,
        config_path: Path,
        temporary_output_dir: Path,
        archive_output_dir: Path,
    ) -> None:
        self._config_path = config_path
        self._temporary_output_dir = temporary_output_dir
        self._archive_output_dir = archive_output_dir

    def load(self) -> MasterConfig:
        try:
            with self._config_path.open(encoding="utf-8") as config_file:
                data = json.load(config_file)
        except FileNotFoundError as error:
            raise errors.ConfigurationError(settings.ERR_CONFIG_NOT_FOUND) from error
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise errors.ConfigurationError(settings.ERR_CONFIG_INVALID) from error
        try:
            return MasterConfig.model_validate(data)
        except ValidationError as error:
            raise errors.ConfigurationError(settings.ERR_CONFIG_INVALID) from error

    def save(self, payload: ArchivePayload) -> Path:
        destination = (
            self._archive_output_dir
            / f"{payload.result.management_id}{settings.ARCHIVE_FILE_SUFFIX}"
        )
        temporary_path: Path | None = None
        try:
            self._temporary_output_dir.mkdir(parents=True, exist_ok=True)
            self._archive_output_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._temporary_output_dir,
                prefix=settings.TEMP_FILE_PREFIX,
                suffix=settings.ARCHIVE_FILE_SUFFIX,
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                json.dump(
                    payload.model_dump(mode="json"),
                    temporary_file,
                    ensure_ascii=False,
                    indent=2,
                )
                temporary_file.write("\n")
            return Path(shutil.move(str(temporary_path), str(destination)))
        except (OSError, TypeError, ValueError) as error:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
            raise errors.ArchiveError(settings.ERR_ARCHIVE_FAILED) from error
