"""Interfaces que el núcleo necesita del mundo exterior (Bloque 3).

Los servicios dependen de estos Protocols; los adaptadores los implementan.

TODO Sesión 1 · Bloque 1 y 3
- ``LLMClient``: un método ``complete`` que recibe ``prompt: str`` y ``max_tokens: int``
  (solo por nombre, con valor por defecto 512) y devuelve ``str``.
- ``Classifier``: un método ``predict`` que recibe una lista de textos y devuelve una
  lista de ``Prediction``.
Pista: en un Protocol, el cuerpo de cada método es solo ``...``.
"""

from typing import Protocol

from ai_service.domain.models import Prediction  


class LLMClient(Protocol):
    def complete(self, prompt: str, *, max_tokens: int = 512) -> str: ...


class Classifier(Protocol):
    def predict(self, textos: list[str]) -> list[Prediction]: ...
