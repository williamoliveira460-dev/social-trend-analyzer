from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class SourceError(RuntimeError):
    """A remote data source failed or returned an invalid response."""


def request_json(
    url: str,
    *,
    method: str = "GET",
    params: dict[str, str | int] | None = None,
    form: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    if params:
        url = f"{url}?{urlencode(params)}"
    request_headers = {"Accept": "application/json", **(headers or {})}
    body = urlencode(form).encode() if form is not None else None
    if form is not None:
        request_headers["Content-Type"] = "application/x-www-form-urlencoded"
    request = Request(url, data=body, headers=request_headers, method=method)

    try:
        with urlopen(request, timeout=20) as response:
            payload = json.loads(response.read())
    except HTTPError as error:
        detail = ""
        try:
            error_payload = json.loads(error.read())
            detail = error_payload.get("error", {}).get("message", "")
            if not detail:
                detail = error_payload.get("message", "")
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError, TypeError):
            pass
        message = f": {detail}" if detail else ""
        raise SourceError(
            f"A fonte respondeu com HTTP {error.code}{message}."
        ) from None
    except URLError as error:
        raise SourceError(f"Falha ao conectar à fonte: {error.reason}.") from None
    except TimeoutError:
        raise SourceError("A fonte demorou demais para responder.") from None
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise SourceError("A fonte retornou uma resposta JSON inválida.") from None

    if not isinstance(payload, dict):
        raise SourceError("A fonte retornou um formato de resposta inesperado.")
    return payload
