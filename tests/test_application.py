import pytest
from pydantic import ValidationError

from uvproject.application.service import GreetUser
from uvproject.schemas.data import GreetingRequest


class StaticGreetingTemplate:
    def get_template(self) -> str:
        return "Hello, {name}!"


def test_greet_user_returns_greeting_message() -> None:
    service = GreetUser(StaticGreetingTemplate())

    response = service.execute(GreetingRequest(name="Aki"))

    assert response.message == "Hello, Aki!"


def test_greeting_request_trims_name() -> None:
    request = GreetingRequest(name="  Aki  ")

    assert request.name == "Aki"


def test_greeting_request_rejects_empty_name() -> None:
    with pytest.raises(ValidationError):
        GreetingRequest(name=" ")
