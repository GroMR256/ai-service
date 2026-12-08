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

from typing import Annotated  # noqa: F401

from pydantic import BaseModel, Field  # noqa: F401


class SummarizeRequest(BaseModel):
    pass  # TODO


class SummarizeResponse(BaseModel):
    pass  # TODO


class ClassifyRequest(BaseModel):
    pass  # TODO


class PredictionOut(BaseModel):
    pass  # TODO


class ClassifyResponse(BaseModel):
    pass  # TODO


class HealthResponse(BaseModel):
    pass  # TODO
