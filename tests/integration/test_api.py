"""Tests de integración de la API con dependencias sustituidas (Bloque 7)."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sklearn.pipeline import Pipeline

from ai_service.adapters.classifier import KeywordClassifier
from ai_service.adapters.llm import FakeLLMClient
from ai_service.api.main import app, get_summarizer, get_text_classifier
from ai_service.config import get_settings
from ai_service.services.classifier import TextClassifier
from ai_service.services.summarizer import Summarizer
from ai_service.training import save_artifacts

KEYWORDS = {"sci.med": ["patient", "medicine"], "rec.autos": ["car", "engine"]}


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health_sin_modelo(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "model_loaded": False}


def test_summaries_ok(client: TestClient) -> None:
    app.dependency_overrides[get_summarizer] = lambda: Summarizer(FakeLLMClient("Resumen."))
    r = client.post("/v1/summaries", json={"text": "hola mundo"})
    assert r.status_code == 200
    assert r.json()["summary"] == "Resumen."
    assert r.json()["prompt_version"] == "resumen-v1"


def test_summaries_usa_el_proveedor_fake_por_defecto(client: TestClient) -> None:
    r = client.post("/v1/summaries", json={"text": "hola mundo"})
    assert r.status_code == 200
    assert "FakeLLMClient" in r.json()["summary"]


@pytest.mark.parametrize(
    "body",
    [
        {"text": ""},
        {"text": "   "},
        {"text": "hola", "max_words": 1000},
        {"max_words": 50},
    ],
)
def test_summaries_request_invalido_devuelve_422(client: TestClient, body: dict) -> None:
    assert client.post("/v1/summaries", json=body).status_code == 422


def test_summaries_proveedor_caido_devuelve_503(client: TestClient) -> None:
    app.dependency_overrides[get_summarizer] = lambda: Summarizer(FakeLLMClient(fail=True))
    r = client.post("/v1/summaries", json={"text": "hola"})
    assert r.status_code == 503
    assert r.json()["detail"] == "Proveedor LLM no disponible"


def test_classifications_ok(client: TestClient) -> None:
    app.dependency_overrides[get_text_classifier] = lambda: TextClassifier(
        KeywordClassifier(KEYWORDS)
    )
    r = client.post("/v1/classifications", json={"texts": ["the patient", "my car"]})
    assert r.status_code == 200
    assert [p["label"] for p in r.json()["predictions"]] == ["sci.med", "rec.autos"]


def test_classifications_sin_modelo_devuelve_503(client: TestClient) -> None:
    r = client.post("/v1/classifications", json={"texts": ["hola"]})
    assert r.status_code == 503


@pytest.mark.parametrize("texts", [[], [""], ["ok", "   "]])
def test_classifications_textos_invalidos_devuelven_422(
    client: TestClient, texts: list[str]
) -> None:
    app.dependency_overrides[get_text_classifier] = lambda: TextClassifier(
        KeywordClassifier(KEYWORDS)
    )
    assert client.post("/v1/classifications", json={"texts": texts}).status_code == 422


def test_request_id_se_propaga(client: TestClient) -> None:
    r = client.get("/health", headers={"x-request-id": "abc-123"})
    assert r.headers["x-request-id"] == "abc-123"


def test_request_id_se_genera_si_no_llega(client: TestClient) -> None:
    assert client.get("/health").headers["x-request-id"]


def test_modelo_entrenado_se_carga_en_el_arranque(
    toy_pipeline: Pipeline, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    model_path = save_artifacts(toy_pipeline, {"f1_macro": 1.0}, tmp_path, "v-test")
    monkeypatch.setenv("AI_MODEL_PATH", str(model_path))
    monkeypatch.setenv("AI_MODEL_VERSION", "v-test")
    get_settings.cache_clear()

    with TestClient(app) as client:
        assert client.get("/health").json()["model_loaded"] is True
        r = client.post("/v1/classifications", json={"texts": ["medicine for the patient"]})

    assert r.status_code == 200
    assert r.json()["predictions"][0]["label"] == "sci.med"
    assert r.json()["model_version"] == "v-test"
