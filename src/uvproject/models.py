"""Application data models."""

import math
import re
from dataclasses import dataclass
from datetime import date

_CODE_PATTERN = re.compile(r"[A-Za-z0-9]+\Z")
_PRIORITIES = {"normal", "urgent"}


class InputValidationError(ValueError):
    """Raised when user or master data is invalid."""


@dataclass(frozen=True)
class UserInput:
    operator: str
    case_code: str
    target_date: date
    priority: str

    @classmethod
    def create(
        cls, operator: str, case_code: str, target_date: str, priority: str
    ) -> "UserInput":
        operator = operator.strip()
        if not operator:
            raise InputValidationError("担当者名は必須です。")
        if not _CODE_PATTERN.fullmatch(case_code):
            raise InputValidationError("案件コードは英数字で入力してください。")
        try:
            parsed_date = date.fromisoformat(target_date)
        except ValueError as error:
            raise InputValidationError(
                "処理対象日は YYYY-MM-DD 形式の有効な日付で入力してください。"
            ) from error
        if parsed_date.isoformat() != target_date:
            raise InputValidationError(
                "処理対象日は YYYY-MM-DD 形式の有効な日付で入力してください。"
            )
        if priority not in _PRIORITIES:
            raise InputValidationError(
                "優先度区分は normal または urgent を指定してください。"
            )
        return cls(operator, case_code, parsed_date, priority)


@dataclass(frozen=True)
class MasterConfig:
    department_code: str
    id_prefix: str
    threshold: float

    @classmethod
    def create(
        cls, department_code: object, id_prefix: object, threshold: object
    ) -> "MasterConfig":
        if not isinstance(department_code, str) or not _CODE_PATTERN.fullmatch(
            department_code
        ):
            raise InputValidationError("部署コードは英数字で指定してください。")
        if not isinstance(id_prefix, str) or not _CODE_PATTERN.fullmatch(id_prefix):
            raise InputValidationError("IDプレフィックスは英数字で指定してください。")
        if (
            isinstance(threshold, bool)
            or not isinstance(threshold, (int, float))
            or not math.isfinite(threshold)
        ):
            raise InputValidationError("基準しきい値は数値で指定してください。")
        return cls(department_code, id_prefix, float(threshold))
