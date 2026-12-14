from uvproject.application.service import GreetUser
from uvproject.infrastructure.greeting_template import SettingsGreetingTemplate
from uvproject.presentation.cli import main

if __name__ == "__main__":
    service = GreetUser(SettingsGreetingTemplate())
    raise SystemExit(main(service))
