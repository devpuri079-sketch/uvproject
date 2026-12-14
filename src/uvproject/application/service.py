"""Greeting use case."""

from uvproject.application.ports import GreetingTemplatePort
from uvproject.schemas.data import GreetingRequest, GreetingResponse


class GreetUser:
    def __init__(self, template_port: GreetingTemplatePort) -> None:
        self._template_port = template_port

    def execute(self, request: GreetingRequest) -> GreetingResponse:
        template = self._template_port.get_template()
        return GreetingResponse(message=template.format(name=request.name))
