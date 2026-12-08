"""Entrenamiento y evaluación del clasificador (laboratorio, paso 3).

TODO Sesión 2 · tests: tests/unit/test_training.py
Toma la lógica del notebook ``notebooks/00_punto_de_partida.ipynb`` y conviértela en
funciones puras y probables. ``scripts/train.py`` ya está escrito y las llama.
"""

import json  # noqa: F401 - lo usarás en save_artifacts
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib  # noqa: F401 - lo usarás en save_artifacts
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: F401
from sklearn.linear_model import LogisticRegression  # noqa: F401
from sklearn.metrics import accuracy_score, f1_score  # noqa: F401
from sklearn.pipeline import Pipeline

CATEGORIAS: tuple[str, ...] = ("comp.graphics", "rec.autos", "sci.med")


@dataclass(frozen=True, slots=True)
class Dataset:
    x_train: list[str]
    y_train: list[str]
    x_test: list[str]
    y_test: list[str]


def build_pipeline(seed: int = 42) -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer(sublinear_tf=True)),
            ("clf", LogisticRegression(max_iter=1000, random_state=seed)),
        ]
    )


# Ya está resuelto: es solo la descarga del dataset (requiere internet la primera vez).
def load_newsgroups(categories: tuple[str, ...] = CATEGORIAS, seed: int = 42) -> Dataset:
    from sklearn.datasets import fetch_20newsgroups  # noqa: PLC0415 - import pesado y opcional

    remove = ("headers", "footers", "quotes")
    train = fetch_20newsgroups(
        subset="train", categories=list(categories), remove=remove, random_state=seed
    )
    test = fetch_20newsgroups(
        subset="test", categories=list(categories), remove=remove, random_state=seed
    )
    names = list(train.target_names)
    return Dataset(
        x_train=list(train.data),
        y_train=[names[int(i)] for i in train.target],
        x_test=list(test.data),
        y_test=[names[int(i)] for i in test.target],
    )


def train_and_evaluate(dataset: Dataset, seed: int = 42) -> tuple[Pipeline, dict[str, Any]]:
    pipeline = build_pipeline(seed)
    pipeline.fit(dataset.x_train, dataset.y_train)
    y_pred = pipeline.predict(dataset.x_test)
    metrics = {
        "f1_macro": round(f1_score(dataset.y_test, y_pred, average='macro'), 4),
        "accuracy": round(accuracy_score(dataset.y_test, y_pred), 4), 
        "n_train": len(dataset.x_train), 
        "n_test": len(dataset.x_test)
    }
    
    return pipeline, metrics


def save_artifacts(
    pipeline: Pipeline, metrics: dict[str, Any], out_dir: Path, model_version: str
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    
    model_path = out_dir / 'model.joblib'
    joblib.dump(pipeline, model_path)
    metrics['model_version'] = model_version

    metrics_path = out_dir / 'metrics.json'
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    return model_path