"""Política de reintentos para llamadas HTTP externas (Bloque 6).

TODO Sesión 6 · tests: tests/unit/test_http_llm_client.py
Solo se reintentan errores transitorios: timeouts, fallas de conexión, 429 y 5xx.
"""

import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential_jitter

REINTENTABLES = frozenset({429, 500, 502, 503, 504})


def es_transitorio(exc: BaseException) -> bool:
    """TODO: True para httpx.TimeoutException, httpx.ConnectError y para
    httpx.HTTPStatusError cuyo status_code esté en REINTENTABLES; False en otro caso.
    """
    if isinstance(exc, httpx.TimeoutException | httpx.ConnectError):
        return True
    return isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code in REINTENTABLES


con_reintentos = retry(
    retry=retry_if_exception(es_transitorio),
    stop=stop_after_attempt(3),
    wait=wait_exponential_jitter(initial=1, max=10),
    reraise=True,
)
