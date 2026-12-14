"""External configuration and archive file operations."""

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from uvproject.models import InputValidationError, MasterConfig


class ConfigurationError(ValueError):
    """Raised when the external master file cannot be loaded."""


class ArchiveError(OSError):
    """Raised when a result archive cannot be written."""


def load_master_config(path: Path) -> MasterConfig:
    try:
        with path.open(encoding="utf-8") as config_file:
            data: Any = json.load(config_file)
    except FileNotFoundError as error:
        raise ConfigurationError(f"外部設定ファイルが見つかりません: {path}") from error
    except json.JSONDecodeError as error:
        raise ConfigurationError(
            f"外部設定ファイルのJSON形式が不正です: {path}"
        ) from error
    except UnicodeDecodeError as error:
        raise ConfigurationError(
            f"外部設定ファイルはUTF-8形式で読み込めません: {path}"
        ) from error
    except OSError as error:
        raise ConfigurationError(f"外部設定ファイルを読み込めません: {path}") from error

    if not isinstance(data, dict):
        raise ConfigurationError("外部設定ファイルのルートはJSONオブジェクトにしてください。")
    try:
        return MasterConfig.create(
            data.get("department_code"), data.get("id_prefix"), data.get("threshold")
        )
    except InputValidationError as error:
        raise ConfigurationError(f"外部設定ファイルの値が不正です: {error}") from error


def write_archive(payload: dict[str, object], output_dir: Path, filename: str) -> Path:
    temporary_path: Path | None = None
    destination = output_dir / filename
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=output_dir,
            prefix=f".{filename}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(payload, temporary_file, ensure_ascii=False, indent=2)
            temporary_file.write("\n")
        os.replace(temporary_path, destination)
    except (OSError, TypeError, ValueError) as error:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError as cleanup_error:
                raise ArchiveError(
                    f"一時ファイルを削除できません: {temporary_path}"
                ) from cleanup_error
        raise ArchiveError(f"結果ファイルを保存できません: {destination}") from error
    return destination
