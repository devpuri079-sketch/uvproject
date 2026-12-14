"""Business use case for validating, transforming, and archiving a request."""

from uvproject import errors
from uvproject.application.ports import ArchiveRepository, MasterConfigRepository
from uvproject.constants import settings
from uvproject.schemas.data import (
    ArchivePayload,
    ConsoleInput,
    ProcessedRecord,
    ProcessResult,
)


class ProcessBusinessData:
    def __init__(
        self,
        master_repository: MasterConfigRepository,
        archive_repository: ArchiveRepository,
    ) -> None:
        self._master_repository = master_repository
        self._archive_repository = archive_repository

    def execute(self, console_input: ConsoleInput) -> ProcessResult:
        master = self._master_repository.load()
        normalized_case_code = console_input.case_code.upper()

        if normalized_case_code.startswith(settings.FORBIDDEN_CASE_PREFIX):
            raise errors.BusinessRuleError(settings.ERR_FORBIDDEN_CASE_CODE)
        if (
            console_input.priority == settings.PRIORITY_URGENT
            and master.threshold < settings.URGENT_MIN_THRESHOLD
        ):
            raise errors.BusinessRuleError(settings.ERR_THRESHOLD_TOO_LOW)

        status_label = (
            settings.STATUS_LABEL_URGENT
            if console_input.priority == settings.PRIORITY_URGENT
            else settings.STATUS_LABEL_NORMAL
        )
        management_id = (
            f"{master.id_prefix.upper()}-{master.department_code.upper()}-"
            f"{normalized_case_code}-{console_input.target_date:{settings.ID_DATE_FORMAT}}"
        )
        record = ProcessedRecord(
            management_id=management_id,
            summary=settings.SUMMARY_FORMAT.format(
                operator=console_input.operator,
                status=status_label,
            ),
            status_label=status_label,
        )
        payload = ArchivePayload(
            input=console_input,
            master=master,
            result=record,
        )
        archive_path = self._archive_repository.save(payload)
        return ProcessResult(record=record, archive_path=str(archive_path))
