"""Tests de contrato para salidas estructuradas de un LLM (Bloque 5)."""

from typing import Literal

import pytest
from pydantic import BaseModel, Field, ValidationError


class Clasificacion(BaseModel):
    categoria: Literal["reclamo", "consulta", "venta"]
    confianza: float = Field(ge=0, le=1)


def test_salida_valida_se_acepta() -> None:
    salida = Clasificacion.model_validate_json('{"categoria": "reclamo", "confianza": 0.9}')
    assert salida.categoria == "reclamo"


@pytest.mark.parametrize(
    "json_crudo",
    [
        '{"categoria": "otro", "confianza": 0.5}',  # categoría fuera del contrato
        '{"categoria": "venta", "confianza": 1.4}',  # confianza fuera de rango
        '{"categoria": "venta"}',  # campo faltante
        "Claro, aquí está tu JSON: {...}",  # texto libre en vez de JSON
    ],
)
def test_salida_invalida_se_rechaza(json_crudo: str) -> None:
    with pytest.raises(ValidationError):
        Clasificacion.model_validate_json(json_crudo)
