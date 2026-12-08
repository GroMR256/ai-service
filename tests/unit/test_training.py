import json
from pathlib import Path

import numpy as np
from sklearn.pipeline import Pipeline

from ai_service.training import Dataset, save_artifacts, train_and_evaluate


def test_train_and_evaluate_devuelve_metricas(toy_dataset: Dataset) -> None:
    _, metrics = train_and_evaluate(toy_dataset)
    assert set(metrics) == {"f1_macro", "accuracy", "n_train", "n_test"}
    assert 0 <= metrics["f1_macro"] <= 1
    assert (metrics["n_train"], metrics["n_test"]) == (12, 6)


def test_entrenamiento_es_reproducible(toy_dataset: Dataset) -> None:
    a, _ = train_and_evaluate(toy_dataset, seed=7)
    b, _ = train_and_evaluate(toy_dataset, seed=7)
    textos = ["medicine for the patient", "opengl rendering"]
    np.testing.assert_allclose(a.predict_proba(textos), b.predict_proba(textos))


def test_save_artifacts_escribe_modelo_y_metricas(toy_pipeline: Pipeline, tmp_path: Path) -> None:
    model_path = save_artifacts(toy_pipeline, {"f1_macro": 0.9}, tmp_path / "out", "v9")
    assert model_path.exists()
    metricas = json.loads((tmp_path / "out" / "metrics.json").read_text(encoding="utf-8"))
    assert metricas == {"f1_macro": 0.9, "model_version": "v9"}
