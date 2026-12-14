"""Infrastructure adapter providing the configured greeting template."""

from uvproject.constants import settings


class SettingsGreetingTemplate:
    def get_template(self) -> str:
        return settings.GREETING_TEMPLATE
