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

import time
import uuid
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Annotated

import structlog
from fastapi import Depends, FastAPI, HTTPException, Request, Response

from ai_service import __version__
from ai_service.adapters.classifier import load_classifier
from ai_service.adapters.llm import build_llm
from ai_service.api.schemas import (
    ClassifyRequest,
    ClassifyResponse,
    HealthResponse,
    PredictionOut,
    SummarizeRequest,
    SummarizeResponse,
)
from ai_service.config import get_settings
from ai_service.domain.errors import LLMUnavailableError, ModelNotLoadedError
from ai_service.logging_config import configure_logging
from ai_service.services.classifier import TextClassifier
from ai_service.services.summarizer import PROMPT_VERSION, Summarizer

log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    app.state.llm = build_llm(settings)
    app.state.classifier = load_classifier(settings.model_path)
    yield
    close = getattr(app.state.llm, "close", None)
    if callable(close):
        close()


app = FastAPI(title="ai-service", version=__version__, lifespan=lifespan)

# TODO 2: middleware de request_id y latencia


def get_summarizer(request: Request) -> Summarizer:
    return Summarizer(request.app.state.llm)


def get_text_classifier(request: Request) -> TextClassifier:
    return TextClassifier(request.app.state.classifier)


@app.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    return HealthResponse(status="ok", model_loaded=request.app.state.classifier is not None)


# TODO 4: endpoints /health, /v1/summaries y /v1/classifications


@app.post("/v1/summaries", response_model=SummarizeResponse)
def summarize(
    body: SummarizeRequest,
    summarizer: Annotated[Summarizer, Depends(get_summarizer)],
) -> SummarizeResponse:
    try:
        summary = summarizer.summarize(body.text, max_words=body.max_words)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except LLMUnavailableError as exc:
        raise HTTPException(status_code=503, detail="Proveedor LLM no disponible") from exc
    return SummarizeResponse(
        summary=summary, model=get_settings().llm_model, prompt_version=PROMPT_VERSION
    )


@app.post("/v1/classifications", response_model=ClassifyResponse)
def classify(
    body: ClassifyRequest,
    classifier: Annotated[TextClassifier, Depends(get_text_classifier)],
) -> ClassifyResponse:
    try:
        resultados = []
        predictions = classifier.classify(body.texts)
        for i in predictions:
            resultados.append(PredictionOut(label=i.label, score=i.score))
        # summarize(body.text, max_words=body.max_words)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ModelNotLoadedError as exc:
        raise HTTPException(status_code=503, detail="Modelo no cargado") from exc
    return ClassifyResponse(predictions=resultados, model_version=get_settings().model_version)


@app.middleware("http")
async def contexto_de_request(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    structlog.contextvars.clear_contextvars()
    request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
    structlog.contextvars.bind_contextvars(request_id=request_id)
    inicio = time.perf_counter()
    response = await call_next(request)

    # TODO: calcula latencia_ms, agrega el header x-request-id a la respuesta
    #       y registra un log "request" con método, ruta, status y latencia
    latencia_ms = (time.perf_counter() - inicio) * 1000
    response.headers["x-request-id"] = request_id
    log.info(
        "request",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        latencia_ms=latencia_ms,
    )
    return response
