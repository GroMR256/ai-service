"""Aplicación FastAPI (Bloque 7).

TODO Sesión 7 · tests: tests/integration/test_api.py
Levantar en local:  uv run fastapi dev src/ai_service/api/main.py

Lo que debes construir:
1. ``lifespan``: lee ``get_settings()``, llama a ``configure_logging``, guarda en
   ``app.state.llm`` el resultado de ``build_llm`` y en ``app.state.classifier`` el de
   ``load_classifier(settings.model_path)``. Al apagar, cierra el LLM si tiene ``close``.
2. Middleware HTTP: liga un ``request_id`` (el header ``x-request-id`` o un uuid4 nuevo)
   con ``structlog.contextvars``, mide la latencia, devuelve el mismo ``x-request-id`` en
   la respuesta y registra un log ``"request"`` con método, ruta, status y latencia.
3. Dependencias ``get_summarizer`` y ``get_text_classifier`` (abajo): construyen el
   servicio con lo que guardó el lifespan en ``request.app.state``.
4. Endpoints:
   - ``GET /health`` → ``HealthResponse`` (``model_loaded`` dice si hay clasificador).
   - ``POST /v1/summaries`` → ``SummarizeResponse``; ``ValueError`` → 422;
     ``LLMUnavailableError`` → 503 con detail ``"Proveedor LLM no disponible"``.
   - ``POST /v1/classifications`` → ``ClassifyResponse``; ``ValueError`` → 422;
     ``ModelNotLoadedError`` → 503. ``model_version`` sale de la configuración.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from ai_service import __version__
from ai_service.services.classifier import TextClassifier
from ai_service.services.summarizer import Summarizer


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    # TODO 1: crea aquí los adaptadores, una sola vez al arrancar
    yield
    # TODO 1: cierra aquí lo que haga falta


app = FastAPI(title="ai-service", version=__version__, lifespan=lifespan)

# TODO 2: middleware de request_id y latencia


def get_summarizer(request: Request) -> Summarizer:
    raise NotImplementedError("TODO Sesión 7: get_summarizer")


def get_text_classifier(request: Request) -> TextClassifier:
    raise NotImplementedError("TODO Sesión 7: get_text_classifier")


# TODO 4: endpoints /health, /v1/summaries y /v1/classifications
