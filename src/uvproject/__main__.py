from uvproject.constants import settings
from uvproject.infrastructure.json_repository import JsonDataRepository
from uvproject.presentation.cli import main

if __name__ == "__main__":
    repository = JsonDataRepository(
        settings.DEFAULT_CONFIG_PATH,
        settings.TEMP_OUTPUT_DIR,
        settings.ARCHIVE_OUTPUT_DIR,
    )
    raise SystemExit(main(repository, repository))
