import pytest

from ai_service.adapters.llm import FakeLLMClient
from ai_service.domain.errors import LLMUnavailableError
from ai_service.services.summarizer import Summarizer


@pytest.fixture
def llm() -> FakeLLMClient:
    return FakeLLMClient(reply="  Resumen corto.  ")


def test_summarize_limpia_espacios(llm: FakeLLMClient) -> None:
    assert Summarizer(llm).summarize("texto largo") == "Resumen corto."


def test_prompt_incluye_limite_de_palabras(llm: FakeLLMClient) -> None:
    Summarizer(llm).summarize("texto", max_words=50)
    assert "50 palabras" in llm.calls[0]


def test_prompt_incluye_el_texto(llm: FakeLLMClient) -> None:
    Summarizer(llm).summarize("contenido original")
    assert llm.calls[0].endswith("contenido original")


@pytest.mark.parametrize("texto", ["", "   ", "\n"])
def test_texto_vacio_falla_sin_llamar_al_llm(llm: FakeLLMClient, texto: str) -> None:
    with pytest.raises(ValueError):
        Summarizer(llm).summarize(texto)
    assert llm.calls == []


def test_error_del_proveedor_se_propaga() -> None:
    with pytest.raises(LLMUnavailableError):
        Summarizer(FakeLLMClient(fail=True)).summarize("texto")
