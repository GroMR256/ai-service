import httpx
import pytest
from pydantic import ValidationError

from ai_service.adapters.classifier import KeywordClassifier
from ai_service.adapters.llm import FakeLLMClient
from ai_service.adapters.retry import es_transitorio
from ai_service.api.schemas import SummarizeRequest
from ai_service.services.summarizer import Summarizer

KEYWORDS = {
    "sci.med": ["patient", "medicine", "doctor"],
    "rec.autos": ["car", "engine", "truck"],
    "comp.graphics": ["opengl", "rendering", "graphics"],
}


def _error_http(status: int) -> httpx.HTTPStatusError:
    request = httpx.Request("POST", "https://llm.test/v1/complete")
    response = httpx.Response(status, request=request)
    return httpx.HTTPStatusError("error", request=request, response=response)


# @pytest.mark.xfail(reason="es_transitorio se implementa en la Sesión 6", strict=True)
@pytest.mark.parametrize(
    ("status", "esperado"),
    [(429, True), (500, True), (503, True), (400, False), (401, False), (404, False)],
)
def test_es_transitorio_segun_status(status: int, esperado: bool) -> None:
    assert es_transitorio(_error_http(status)) is esperado


# @pytest.mark.xfail(reason="es_transitorio se implementa en la Sesión 6", strict=True)
def test_es_transitorio_segun_timeout() -> None:
    assert es_transitorio(httpx.ConnectTimeout("lento"))


def test_test_keyword_classifier_minuscula() -> None:
    pred_1, pred_2 = (
        KeywordClassifier(KEYWORDS).predict(["CAR ENGINE"])[0],
        KeywordClassifier(KEYWORDS).predict(["car engine"])[0],
    )
    assert pred_1.label == pred_2.label
    assert pred_1.score == pred_2.score


@pytest.fixture
def llm() -> FakeLLMClient:
    return FakeLLMClient(reply="  Resumen corto.  ")


def test_summarizer_max_words(llm: FakeLLMClient) -> None:
    Summarizer(llm).summarize("texto")
    assert "80 palabras" in llm.calls[0]


# @pytest.mark.xfail(reason="es_transitorio se implementa en la Sesión 7", strict=True)
def test_summarize_request_max_words() -> None:
    with pytest.raises(ValidationError):
        SummarizeRequest(text="hola", max_words=9)
