import asyncio
from dataclasses import dataclass
from typing import Any, Literal, Protocol


@dataclass(frozen=True)
class Request:
    url: str
    method: Literal['GET', 'POST', 'PUT', 'PATCH', 'DELETE']
    headers: dict[str, Any]
    body: Any
    params: dict[str, Any]


@dataclass(frozen=True)
class Response:
    request: Request
    status: int
    headers: dict[str, Any]
    body: Any


class HTTPClient(Protocol):
    async def request(self, request: Request) -> Response: ...


class DummyHTTPClient:
    async def request(self, request: Request) -> Response:
        await asyncio.sleep(0.1)
        return Response(request=request, status=200, headers={}, body=None)
