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
        pipeline = joblib.load(path)
        return cls(pipeline)

    def predict(self, texts: list[str]) -> list[Prediction]:
        results = []
        probas = self._pipeline.predict_proba(texts)  
        classes = self._pipeline.classes_            
        for row in probas:
            best = int(row.argmax())                 # índice de la clase más probable
            label = classes[best]
            score = row[best]            
            results.append(Prediction(label, score))
        return results

class KeywordClassifier:
    """Adapter alternativo basado en reglas de palabras clave.

    TODO: para cada texto (sin distinguir mayúsculas) cuenta cuántas veces aparecen las
    palabras de cada etiqueta. Gana la etiqueta con más coincidencias y su ``score`` es
    coincidencias_de_la_ganadora / total_de_coincidencias. Sin coincidencias, devuelve
    ``Prediction(label=default, score=0.0)``.
    """

    def __init__(self, keywords: dict[str, list[str]], default: str = "desconocido") -> None:
        #raise NotImplementedError("TODO Sesión 3: KeywordClassifier.__init__")
        self.keywords = {
            label: [word.lower() for word in words] for label, words in keywords.items()
        }
        self.default = default

    def predict(self, texts: list[str]) -> list[Prediction]:
        results = []
        for texto in texts:
            max_score = 0
            max_label = self.default
            score_global = 0
            for label, palabras in self.keywords.items():
                score = sum(texto.lower().count(p) for p in palabras)
                score_global = score_global + score
                if score > max_score:
                    max_score = score
                    max_label = label
            if score_global > 0:
                label = max_label
                score = max_score / score_global      
            else:
                label = self.default
                score = 0.0          
            results.append(Prediction(label, score))
        return results

def load_classifier(path: str | Path) -> Classifier | None:
    """TODO: si el archivo existe, devuelve un ``SklearnClassifier`` cargado; si no,
    ``None`` (el servicio debe arrancar aunque todavía no hayas entrenado).
    """
    if Path(path).exists():
        return SklearnClassifier.from_path(path)
    else : None
