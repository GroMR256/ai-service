"""Caso de uso: clasificar textos con cualquier implementación de ``Classifier``.

TODO Sesión 3 · tests: tests/unit/test_classifiers.py
"""

from ai_service.domain.errors import ModelNotLoadedError  # noqa: F401
from ai_service.domain.models import Prediction
from ai_service.domain.ports import Classifier


class TextClassifier:
    def __init__(self, classifier: Classifier | None) -> None:
        self._classifier = classifier        

    def classify(self, texts: list[str]) -> list[Prediction]:
        if self._classifier is None:
            raise ModelNotLoadedError("El clasificador no está cargado")        
        if not texts:
            raise ValueError("El texto está vacío")
        cleaned = [t.strip() for t in texts]
        if any(not t for t in cleaned):
            raise ValueError("El texto está vacío")
        pred = self._classifier.predict(cleaned)
        return pred