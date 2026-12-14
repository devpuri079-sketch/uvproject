"""Business rules and data transformation."""

from dataclasses import asdict, dataclass

from uvproject.models import MasterConfig, UserInput

URGENT_MINIMUM_THRESHOLD = 50
FORBIDDEN_CASE_PREFIX = "TEST"
PRIORITY_LABELS = {"normal": "通常対応", "urgent": "至急対応"}


class BusinessRuleError(ValueError):
    """Raised when a request violates a business rule."""


@dataclass(frozen=True)
class ProcessedRecord:
    management_id: str
    summary: str
    status_label: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def process(user_input: UserInput, master: MasterConfig) -> ProcessedRecord:
    case_code = user_input.case_code.upper()
    if case_code.startswith(FORBIDDEN_CASE_PREFIX):
        raise BusinessRuleError(
            f"案件コードに禁止プレフィックス「{FORBIDDEN_CASE_PREFIX}」は使用できません。"
        )
    if (
        user_input.priority == "urgent"
        and master.threshold < URGENT_MINIMUM_THRESHOLD
    ):
        raise BusinessRuleError(
            f"至急対応には基準しきい値{URGENT_MINIMUM_THRESHOLD}以上が必要です。"
        )

    status_label = PRIORITY_LABELS[user_input.priority]
    management_id = (
        f"{master.id_prefix.upper()}-{master.department_code.upper()}-"
        f"{case_code}-{user_input.target_date:%Y%m%d}"
    )
    summary = f"{user_input.operator}さんの案件を「{status_label}」として受け付けました。"
    return ProcessedRecord(management_id, summary, status_label)


def create_archive_payload(
    user_input: UserInput, master: MasterConfig, record: ProcessedRecord
) -> dict[str, object]:
    return {
        "input": {
            "operator": user_input.operator,
            "case_code": user_input.case_code,
            "target_date": user_input.target_date.isoformat(),
            "priority": user_input.priority,
        },
        "master": {
            "department_code": master.department_code,
            "id_prefix": master.id_prefix,
            "threshold": master.threshold,
        },
        "result": record.to_dict(),
    }
