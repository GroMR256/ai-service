"""Adaptadores de LLM y su factory (Bloques 3 y 6)."""

import httpx

from ai_service.adapters.retry import con_reintentos
from ai_service.config import Settings
from ai_service.domain.errors import LLMUnavailableError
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
        self.client = httpx.Client(
            base_url=base_url, timeout=timeout_s, headers={"Authorization": f"Bearer {api_key}"}
        )
        self.model = model

    def complete(self, prompt: str, *, max_tokens: int = 512) -> str:
        try:
            return self._post(prompt, max_tokens)
        except httpx.HTTPError as exc:
            raise LLMUnavailableError("Fallo del proveedor HTTP") from exc
        # httpx.
        # raise NotImplementedError("TODO Sesión 6: HttpLLMClient.complete")

    @con_reintentos
    def _post(self, prompt: str, max_tokens: int) -> str:
        response = self.client.post(
            "/v1/complete", json={"model": self.model, "prompt": prompt, "max_tokens": max_tokens}
        )
        response.raise_for_status()
        return str(response.json()["text"])

    def close(self) -> None:
        self.client.close()
        # raise NotImplementedError("TODO Sesión 6: HttpLLMClient.close")


class FakeLLMClient:
    """Doble de prueba: respuestas deterministas y registro de llamadas."""

    def __init__(self, reply: str = "ok", *, fail: bool = False) -> None:
        self.reply = reply
        self.fail = fail
        self.calls: list[str] = []

    def complete(self, prompt: str, *, max_tokens: int = 512) -> str:
        self.calls.append(prompt)
        if self.fail:
            raise LLMUnavailableError("Fallo simulado del proveedor")
        return self.reply


def build_llm(settings: Settings) -> LLMClient:
    """Factory: el único lugar que decide qué implementación se usa.

    TODO Sesión 6 · tests: tests/unit/test_config.py
    - ``llm_provider == "fake"`` → ``FakeLLMClient`` cuya respuesta contenga el texto
      "FakeLLMClient" (la API lo verifica).
    - ``"http"`` → ``HttpLLMClient`` con los valores de ``settings``
      (usa ``get_secret_value()`` para la clave).
    """
    if settings.llm_provider == "fake":
        return FakeLLMClient(reply="Resumen simulado por FakeLLMClient")
    elif settings.llm_provider == "http":
        return HttpLLMClient(
            settings.llm_base_url,
            settings.llm_api_key.get_secret_value(),
            settings.llm_model,
            timeout_s=settings.llm_timeout_s,
        )
    else:
        raise ValueError(f"Proveedor de LLM desconocido: {settings.llm_provider}")
    # raise NotImplementedError("TODO Sesión 6: build_llm")


# def __init__(self, base_url: str, api_key: str, model: str, timeout_s: float = 30.0) -> None:
