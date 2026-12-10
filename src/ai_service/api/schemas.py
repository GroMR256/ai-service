"""Esquemas de la API: el contrato con los clientes (Bloque 7).

TODO Sesión 7 · tests: tests/integration/test_api.py
Define los campos de cada modelo. Pista: un tipo reutilizable
``Texto = Annotated[str, Field(min_length=1, max_length=20_000)]`` te sirve en dos lugares.

| Modelo            | Campos                                                                 |
| SummarizeRequest  | text: Texto · max_words: int (default 80, entre 10 y 300)              |
| SummarizeResponse | summary: str · model: str · prompt_version: str                        |
| ClassifyRequest   | texts: lista de Texto, entre 1 y 100 elementos                         |
| PredictionOut     | label: str · score: float entre 0 y 1                                  |
| ClassifyResponse  | predictions: list[PredictionOut] · model_version: str                  |
| HealthResponse    | status: str · model_loaded: bool                                       |
"""

from typing import Annotated

from pydantic import BaseModel, Field

Texto = Annotated[str, Field(min_length=1, max_length=20_000)]


class SummarizeRequest(BaseModel):
    text: Texto
    max_words: int = Field(default=80, ge=10, le=300)


class SummarizeResponse(BaseModel):
    summary: str
    model: str
    prompt_version: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool


class ClassifyRequest(BaseModel):
    texts: list[Texto] = Field(min_length=1, max_length=100)


class PredictionOut(BaseModel):
    label: str
    score: float


class ClassifyResponse(BaseModel):
    predictions: list[PredictionOut]
    model_version: str
    # prompt_version=PROMPT_VERSION
