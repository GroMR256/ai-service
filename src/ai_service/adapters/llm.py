"""Adaptadores de LLM y su factory (Bloques 3 y 6)."""

import httpx  # noqa: F401 - lo usarás en HttpLLMClient

from ai_service.adapters.retry import con_reintentos
from ai_service.config import Settings
from ai_service.domain.errors import LLMUnavailableError  # noqa: F401
from ai_service.domain.ports import LLMClient


class HttpLLMClient:
    """Adapter hacia la API HTTP de un proveedor (endpoint ``/v1/complete`` ilustrativo).

    TODO Sesión 6 · tests: tests/unit/test_http_llm_client.py
    - ``__init__``: crea un ``httpx.Client`` con base_url, timeout y el header
      ``Authorization: Bearer <api_key>``; guarda el modelo.
    - ``_post``: POST a ``/v1/complete`` con JSON ``{"model", "prompt", "max_tokens"}``,
      ``raise_for_status()`` y devuelve el campo ``"text"`` de la respuesta.
    - ``complete``: llama a ``_post`` y convierte cualquier ``httpx.HTTPError`` en
      ``LLMUnavailableError`` (relanza con ``from exc``).
    - ``close``: cierra el cliente httpx.
    """

    def __init__(self, base_url: str, api_key: str, model: str, timeout_s: float = 30.0) -> None:
        raise NotImplementedError("TODO Sesión 6: HttpLLMClient.__init__")

    def complete(self, prompt: str, *, max_tokens: int = 512) -> str:
        raise NotImplementedError("TODO Sesión 6: HttpLLMClient.complete")

    @con_reintentos
    def _post(self, prompt: str, max_tokens: int) -> str:
        raise NotImplementedError("TODO Sesión 6: HttpLLMClient._post")

    def close(self) -> None:
        raise NotImplementedError("TODO Sesión 6: HttpLLMClient.close")


class FakeLLMClient:
    """Doble de prueba: respuestas deterministas y registro de llamadas.

    TODO Sesión 3 · tests: tests/unit/test_summarizer.py
    - Guarda ``reply`` y ``fail``; inicia ``self.calls`` como lista vacía.
    - ``complete`` agrega el prompt a ``calls``; si ``fail`` es True lanza
      ``LLMUnavailableError``; si no, devuelve ``reply``.
    """

    def __init__(self, reply: str = "ok", *, fail: bool = False) -> None:
        raise NotImplementedError("TODO Sesión 3: FakeLLMClient.__init__")

    def complete(self, prompt: str, *, max_tokens: int = 512) -> str:
        raise NotImplementedError("TODO Sesión 3: FakeLLMClient.complete")


def build_llm(settings: Settings) -> LLMClient:
    """Factory: el único lugar que decide qué implementación se usa.

    TODO Sesión 6 · tests: tests/unit/test_config.py
    - ``llm_provider == "fake"`` → ``FakeLLMClient`` cuya respuesta contenga el texto
      "FakeLLMClient" (la API lo verifica).
    - ``"http"`` → ``HttpLLMClient`` con los valores de ``settings``
      (usa ``get_secret_value()`` para la clave).
    """
    raise NotImplementedError("TODO Sesión 6: build_llm")
