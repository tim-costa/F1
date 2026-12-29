"""Cliente HTTP da API OpenF1."""

import logging
import time
from collections.abc import Mapping
from http import HTTPStatus
from types import TracebackType
from typing import Any, Self

import httpx
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_random_exponential,
)

from f1.exceptions import IngestionError

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5
MAX_WAIT_SECONDS = 60
NO_RESULTS_DETAIL = "No results found."


def _is_transient(error: BaseException) -> bool:
    if isinstance(error, httpx.HTTPStatusError):
        status = error.response.status_code
        return status == HTTPStatus.TOO_MANY_REQUESTS or error.response.is_server_error
    return isinstance(error, httpx.TransportError)


def _is_empty_result(response: httpx.Response) -> bool:
    """Reconhece o 404 que a API usa para indicar consulta sem resultados."""
    if response.status_code != HTTPStatus.NOT_FOUND:
        return False
    try:
        payload = response.json()
    except ValueError:
        return False
    return isinstance(payload, dict) and payload.get("detail") == NO_RESULTS_DETAIL


class OpenF1Client:
    """Origem de dados da OpenF1. Use como context manager."""

    def __init__(
        self,
        base_url: str,
        timeout_seconds: float,
        interval_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        """Cria o cliente HTTP. ``transport`` permite simular a API em testes."""
        self._client = httpx.Client(base_url=base_url, timeout=timeout_seconds, transport=transport)
        self._interval_seconds = interval_seconds
        self._last_request_at: float | None = None

    def __enter__(self) -> Self:
        """Devolve o próprio cliente."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Fecha as conexões HTTP."""
        self._client.close()

    def fetch(self, endpoint: str, params: Mapping[str, str | int]) -> list[dict[str, Any]]:
        """Busca os registros de um endpoint. Uma consulta sem resultados devolve lista vazia.

        Raises:
            IngestionError: Se a API falhar após as tentativas permitidas ou
                responder em formato inesperado.
        """
        try:
            payload = self._request(endpoint, params)
        except httpx.HTTPError as error:
            raise IngestionError(f"Falha ao consultar {endpoint}") from error
        except ValueError as error:
            raise IngestionError(f"Resposta de {endpoint} não é um JSON válido") from error
        if not isinstance(payload, list):
            raise IngestionError(f"Resposta de {endpoint} não é uma lista de registros")
        return payload

    @retry(
        retry=retry_if_exception(_is_transient),
        stop=stop_after_attempt(MAX_ATTEMPTS),
        wait=wait_random_exponential(max=MAX_WAIT_SECONDS),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    def _request(self, endpoint: str, params: Mapping[str, str | int]) -> Any:  # noqa: ANN401 - JSON externo ainda não validado
        self._wait_for_interval()
        response = self._client.get(endpoint, params=dict(params))
        if _is_empty_result(response):
            return []
        response.raise_for_status()
        return response.json()

    def _wait_for_interval(self) -> None:
        if self._last_request_at is not None:
            elapsed = time.monotonic() - self._last_request_at
            if elapsed < self._interval_seconds:
                time.sleep(self._interval_seconds - elapsed)
        self._last_request_at = time.monotonic()
