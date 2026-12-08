"""Ejercicio 6: reintentos del cliente HTTP, probados con respx y sin red."""

import json
from collections.abc import Iterator

import httpx
import pytest
import respx
from tenacity import wait_none

from ai_service.adapters.llm import HttpLLMClient
from ai_service.domain.errors import LLMUnavailableError

BASE_URL = "https://llm.test"
ENDPOINT = f"{BASE_URL}/v1/complete"


@pytest.fixture(autouse=True)
def sin_espera_entre_reintentos(monkeypatch: pytest.MonkeyPatch) -> None:
    """Los tests corren en milisegundos: sin backoff real entre intentos."""
    monkeypatch.setattr(HttpLLMClient._post.retry, "wait", wait_none())  # type: ignore[attr-defined]


@pytest.fixture
def client() -> Iterator[HttpLLMClient]:
    c = HttpLLMClient(BASE_URL, "clave-de-prueba", "modelo-x", timeout_s=1)
    yield c
    c.close()


@respx.mock
def test_respuesta_ok_envia_modelo_y_credenciales(client: HttpLLMClient) -> None:
    route = respx.post(ENDPOINT).mock(return_value=httpx.Response(200, json={"text": "hola"}))
    assert client.complete("prompt", max_tokens=64) == "hola"
    request = route.calls.last.request
    assert request.headers["Authorization"] == "Bearer clave-de-prueba"
    assert json.loads(request.content) == {
        "model": "modelo-x",
        "prompt": "prompt",
        "max_tokens": 64,
    }


@respx.mock
def test_un_503_se_reintenta(client: HttpLLMClient) -> None:
    route = respx.post(ENDPOINT).mock(
        side_effect=[httpx.Response(503), httpx.Response(200, json={"text": "hola"})]
    )
    assert client.complete("prompt") == "hola"
    assert route.call_count == 2


@respx.mock
def test_un_timeout_se_reintenta(client: HttpLLMClient) -> None:
    route = respx.post(ENDPOINT).mock(
        side_effect=[httpx.ConnectTimeout("lento"), httpx.Response(200, json={"text": "hola"})]
    )
    assert client.complete("prompt") == "hola"
    assert route.call_count == 2


@respx.mock
def test_tres_503_terminan_en_error_propio(client: HttpLLMClient) -> None:
    route = respx.post(ENDPOINT).mock(return_value=httpx.Response(503))
    with pytest.raises(LLMUnavailableError):
        client.complete("prompt")
    assert route.call_count == 3


@respx.mock
def test_un_401_no_se_reintenta(client: HttpLLMClient) -> None:
    route = respx.post(ENDPOINT).mock(return_value=httpx.Response(401))
    with pytest.raises(LLMUnavailableError):
        client.complete("prompt")
    assert route.call_count == 1
