import pytest
from pydantic import ValidationError

from ai_service.adapters.llm import FakeLLMClient, HttpLLMClient, build_llm
from ai_service.config import Settings


def test_variables_de_entorno_cambian_la_config(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_LLM_PROVIDER", "http")
    monkeypatch.setenv("AI_LLM_API_KEY", "super-secreta")
    settings = Settings()
    assert settings.llm_provider == "http"
    assert settings.llm_api_key.get_secret_value() == "super-secreta"


def test_el_secreto_no_aparece_al_imprimir(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_LLM_API_KEY", "super-secreta")
    assert "super-secreta" not in repr(Settings())


def test_valor_invalido_falla_al_arrancar(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_LLM_PROVIDER", "proveedor-inexistente")
    with pytest.raises(ValidationError):
        Settings()


def test_factory_elige_la_implementacion_segun_config() -> None:
    assert isinstance(build_llm(Settings(llm_provider="fake")), FakeLLMClient)
    real = build_llm(Settings(llm_provider="http"))
    assert isinstance(real, HttpLLMClient)
    real.close()
