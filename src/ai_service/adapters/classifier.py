"""Adaptadores de clasificación (Bloque 3, Ejercicio 3).

TODO Sesión 3 · tests: tests/unit/test_classifiers.py
Los dos adaptadores deben cumplir el Protocol ``Classifier``: el servicio no cambia al
alternar entre ellos.
"""

from pathlib import Path
from typing import Any

import joblib  # noqa: F401 - lo usarás en from_path

from ai_service.domain.models import Prediction
from ai_service.domain.ports import Classifier


class SklearnClassifier:
    """Adapter que envuelve un Pipeline de scikit-learn entrenado."""

    def __init__(self, pipeline: Any) -> None:
        self._pipeline = pipeline

    @classmethod
    def from_path(cls, path: str | Path) -> "SklearnClassifier":
        """TODO: carga el pipeline con joblib (que usa pickle: solo archivos tuyos)."""
        raise NotImplementedError("TODO Sesión 3: SklearnClassifier.from_path")

    def predict(self, texts: list[str]) -> list[Prediction]:
        """TODO: con ``predict_proba`` y ``classes_``, devuelve para cada texto la etiqueta
        de mayor probabilidad y esa probabilidad como ``score``.
        """
        raise NotImplementedError("TODO Sesión 3: SklearnClassifier.predict")


class KeywordClassifier:
    """Adapter alternativo basado en reglas de palabras clave.

    TODO: para cada texto (sin distinguir mayúsculas) cuenta cuántas veces aparecen las
    palabras de cada etiqueta. Gana la etiqueta con más coincidencias y su ``score`` es
    coincidencias_de_la_ganadora / total_de_coincidencias. Sin coincidencias, devuelve
    ``Prediction(label=default, score=0.0)``.
    """

    def __init__(self, keywords: dict[str, list[str]], default: str = "desconocido") -> None:
        raise NotImplementedError("TODO Sesión 3: KeywordClassifier.__init__")

    def predict(self, texts: list[str]) -> list[Prediction]:
        raise NotImplementedError("TODO Sesión 3: KeywordClassifier.predict")


def load_classifier(path: str | Path) -> Classifier | None:
    """TODO: si el archivo existe, devuelve un ``SklearnClassifier`` cargado; si no,
    ``None`` (el servicio debe arrancar aunque todavía no hayas entrenado).
    """
    raise NotImplementedError("TODO Sesión 3: load_classifier")
