from pathlib import Path

import pytest
from sklearn.pipeline import Pipeline

from ai_service.adapters.classifier import KeywordClassifier, SklearnClassifier, load_classifier
from ai_service.domain.errors import ModelNotLoadedError
from ai_service.domain.ports import Classifier
from ai_service.services.classifier import TextClassifier
from ai_service.training import save_artifacts

KEYWORDS = {
    "sci.med": ["patient", "medicine", "doctor"],
    "rec.autos": ["car", "engine", "truck"],
    "comp.graphics": ["opengl", "rendering", "graphics"],
}
TEXTOS = ["medicine for the patient", "car engine oil", "opengl graphics rendering"]
ESPERADO = ["sci.med", "rec.autos", "comp.graphics"]


def test_sklearn_classifier_predice_etiquetas_conocidas(toy_pipeline: Pipeline) -> None:
    preds = SklearnClassifier(toy_pipeline).predict(TEXTOS)
    assert [p.label for p in preds] == ESPERADO
    assert all(0 <= p.score <= 1 for p in preds)


def test_sklearn_classifier_se_guarda_y_carga(toy_pipeline: Pipeline, tmp_path: Path) -> None:
    model_path = save_artifacts(toy_pipeline, {"f1_macro": 1.0}, tmp_path, "test")
    cargado = SklearnClassifier.from_path(model_path)
    assert [p.label for p in cargado.predict(TEXTOS)] == ESPERADO


def test_keyword_classifier_elige_la_etiqueta_con_mas_coincidencias() -> None:
    pred = KeywordClassifier(KEYWORDS).predict(["the car engine and the truck"])[0]
    assert pred.label == "rec.autos"
    assert pred.score == 1.0


def test_keyword_classifier_sin_coincidencias_devuelve_default() -> None:
    pred = KeywordClassifier(KEYWORDS, default="otro").predict(["nada que ver"])[0]
    assert (pred.label, pred.score) == ("otro", 0.0)


@pytest.mark.parametrize("impl", ["sklearn", "keywords"])
def test_el_servicio_funciona_con_cualquier_implementacion(
    impl: str, toy_pipeline: Pipeline
) -> None:
    """Ejercicio 3: el servicio no cambia al alternar entre adaptadores."""
    clf: Classifier = (
        SklearnClassifier(toy_pipeline) if impl == "sklearn" else KeywordClassifier(KEYWORDS)
    )
    preds = TextClassifier(clf).classify(TEXTOS)
    assert [p.label for p in preds] == ESPERADO


def test_text_classifier_sin_modelo_falla() -> None:
    with pytest.raises(ModelNotLoadedError):
        TextClassifier(None).classify(["hola"])


@pytest.mark.parametrize("textos", [[], ["ok", "   "]])
def test_text_classifier_rechaza_textos_vacios(textos: list[str]) -> None:
    with pytest.raises(ValueError):
        TextClassifier(KeywordClassifier(KEYWORDS)).classify(textos)


def test_load_classifier_devuelve_none_si_no_hay_modelo(tmp_path: Path) -> None:
    assert load_classifier(tmp_path / "no-existe.joblib") is None
