"""Caso de uso: clasificar textos con cualquier implementación de ``Classifier``.

TODO Sesión 3 · tests: tests/unit/test_classifiers.py
"""

from ai_service.domain.errors import ModelNotLoadedError  # noqa: F401
from ai_service.domain.models import Prediction
from ai_service.domain.ports import Classifier


class TextClassifier:
    def __init__(self, classifier: Classifier | None) -> None:
        raise NotImplementedError("TODO Sesión 3: TextClassifier.__init__")

    def classify(self, texts: list[str]) -> list[Prediction]:
        """TODO:
        - Sin clasificador (``None``) → ``ModelNotLoadedError``.
        - Lista vacía o algún texto vacío tras ``strip()`` → ``ValueError``.
        - Si no, delega en el clasificador con los textos limpios.
        """
        raise NotImplementedError("TODO Sesión 3: TextClassifier.classify")
