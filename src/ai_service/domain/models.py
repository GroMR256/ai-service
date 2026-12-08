"""Entidades del dominio (Bloque 1)."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Prediction:
    """Resultado de clasificar un texto."""

    label: str
    score: float
