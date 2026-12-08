"""Política de reintentos para llamadas HTTP externas (Bloque 6).

TODO Sesión 6 · tests: tests/unit/test_http_llm_client.py
Solo se reintentan errores transitorios: timeouts, fallas de conexión, 429 y 5xx.
"""

from collections.abc import Callable
from typing import Any

import httpx  # noqa: F401 - lo usarás en es_transitorio

REINTENTABLES = frozenset({429, 500, 502, 503, 504})


def es_transitorio(exc: BaseException) -> bool:
    """TODO: True para httpx.TimeoutException, httpx.ConnectError y para
    httpx.HTTPStatusError cuyo status_code esté en REINTENTABLES; False en otro caso.
    """
    raise NotImplementedError("TODO Sesión 6: es_transitorio")


def con_reintentos[F: Callable[..., Any]](func: F) -> F:
    """Decorador provisional que NO reintenta nada.

    TODO: reemplázalo por ``retry(...)`` de tenacity: reintenta si ``es_transitorio``,
    máximo 3 intentos, espera exponencial con jitter (inicial 1 s, máximo 10 s) y
    ``reraise=True``. Los tests desactivan la espera a través de ``.retry.wait``,
    un atributo que solo existe cuando usas tenacity.
    """
    return func
