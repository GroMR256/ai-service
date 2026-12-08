"""Fixtures compartidas. Ningún test de esta suite toca la red (salvo los marcados ``slow``)."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sklearn.pipeline import Pipeline

from ai_service.config import get_settings
from ai_service.training import Dataset, train_and_evaluate

# Datos de juguete versionados con el código: pequeños, deterministas y sin descargas.
TOY_TEXTS: dict[str, list[str]] = {
    "sci.med": [
        "the doctor prescribed medicine for the patient",
        "symptoms of the disease improved after treatment",
        "the patient visited the clinic for a blood test",
        "vaccine trials show a strong immune response",
        "the doctor reviewed the treatment plan with the patient",
        "new medicine reduces symptoms of chronic disease",
    ],
    "rec.autos": [
        "the car engine needs a new oil change",
        "my truck has a manual transmission",
        "the dealer offered a good price on the sedan",
        "new brake pads and tires for the car",
        "the car engine overheated on the highway",
        "the dealer checked the transmission of my truck",
    ],
    "comp.graphics": [
        "rendering 3d graphics with opengl",
        "image compression formats like jpeg and png",
        "the graphics card renders polygons fast",
        "ray tracing algorithm for realistic images",
        "opengl rendering of polygons and textures",
        "convert png images to jpeg compression",
    ],
}


@pytest.fixture(autouse=True)
def entorno_de_prueba(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Aísla cada test del entorno local: proveedor fake y sin modelo entrenado."""
    monkeypatch.setenv("AI_LLM_PROVIDER", "fake")
    monkeypatch.setenv("AI_MODEL_PATH", str(tmp_path / "sin-modelo.joblib"))
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture(scope="session")
def toy_dataset() -> Dataset:
    x_train, y_train, x_test, y_test = [], [], [], []
    for label, texts in TOY_TEXTS.items():
        x_train += texts[:4]
        y_train += [label] * 4
        x_test += texts[4:]
        y_test += [label] * 2
    return Dataset(x_train=x_train, y_train=y_train, x_test=x_test, y_test=y_test)


@pytest.fixture(scope="session")
def toy_pipeline(toy_dataset: Dataset) -> Pipeline:
    pipeline, _ = train_and_evaluate(toy_dataset, seed=42)
    return pipeline
