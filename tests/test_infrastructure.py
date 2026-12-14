from uvproject.constants import settings
from uvproject.infrastructure.greeting_template import SettingsGreetingTemplate


def test_settings_greeting_template_provides_configured_template() -> None:
    template = SettingsGreetingTemplate()

    assert template.get_template() == settings.GREETING_TEMPLATE
