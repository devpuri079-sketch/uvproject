"""Shared application settings."""

from pathlib import Path

DEFAULT_CONFIG_PATH: Path = Path("samples/master.json")
TEMP_OUTPUT_DIR: Path = Path("temp_output")
ARCHIVE_OUTPUT_DIR: Path = Path("output")

URGENT_MIN_THRESHOLD: int = 50
DEFAULT_THRESHOLD: int = 100
FORBIDDEN_CASE_PREFIX: str = "NG"

EXIT_SUCCESS: int = 0
EXIT_INPUT_ERROR: int = 2
EXIT_ARCHIVE_ERROR: int = 3

PRIORITY_URGENT: str = "urgent"
PRIORITY_NORMAL: str = "normal"

STATUS_LABEL_URGENT: str = "至急対応"
STATUS_LABEL_NORMAL: str = "通常対応"

ERR_CONFIG_NOT_FOUND: str = "外部設定ファイルが見つかりません。"
ERR_CONFIG_INVALID: str = "外部設定ファイルの内容が不正です。"
ERR_THRESHOLD_TOO_LOW: str = "至急案件の基準しきい値を満たしていません。"
ERR_FORBIDDEN_CASE_CODE: str = "禁止プレフィックスを含む案件コードです。"
ERR_INPUT_INVALID: str = "入力値が不正です。"
ERR_INPUT_INTERRUPTED: str = "入力が終了しました。"
ERR_ARCHIVE_FAILED: str = "結果ファイルを保存できません。"

CASE_CODE_PATTERN: str = r"^[A-Za-z0-9]+$"
ID_DATE_FORMAT: str = "%Y%m%d"
ARCHIVE_FILE_SUFFIX: str = ".json"
TEMP_FILE_PREFIX: str = "uvproject-"

CLI_DESCRIPTION: str = "業務データを検証・加工し、結果をJSONアーカイブとして保存します。"
PROMPT_OPERATOR: str = "担当者名: "
PROMPT_CASE_CODE: str = "案件コード: "
PROMPT_TARGET_DATE: str = "処理対象日 (YYYY-MM-DD): "
PROMPT_PRIORITY: str = "優先度区分 (normal/urgent): "
SUMMARY_FORMAT: str = "{operator}さんの案件を「{status}」として受け付けました。"
