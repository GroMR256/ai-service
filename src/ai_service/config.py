"""Configuración leída del entorno y validada al arrancar (Bloque 6).

TODO Sesión 6 · Bloque 6 — tests: tests/unit/test_config.py
Agrega a ``Settings`` estos campos (el prefijo AI_ ya está configurado):

| Campo           | Tipo                                   | Default                     |
| env             | Literal["local", "dev", "prod"]        | "local"                     |
| log_level       | str                                    | "INFO"                      |
| llm_provider    | Literal["fake", "http"]                | "fake"                      |
| llm_base_url    | str                                    | "https://api.example.com"   |
| llm_api_key     | SecretStr (no se imprime en logs)      | SecretStr("")               |
| llm_model       | str                                    | "modelo-x"                  |
| llm_timeout_s   | float                                  | 30.0                        |
| model_path      | str                                    | "artifacts/model.joblib"    |
| model_version   | str                                    | "v1"                        |
"""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AI_", env_file=".env", extra="ignore")

    # TODO: declara aquí los campos de la tabla del docstring
    env: Literal["local", "dev", "prod"] = "local"
    log_level: str = "INFO"
    llm_provider: Literal["fake", "http"] = "fake"
    llm_base_url: str = "https://api.example.com"
    llm_api_key: SecretStr = SecretStr("")
    llm_model: str = "modelo-x"
    llm_timeout_s: float = 30.0
    model_path: str = "artifacts/model.joblib"
    model_version: str = "v1"


# Ya está resuelto: los tests usan get_settings.cache_clear() para aislar cada caso.
@lru_cache
def get_settings() -> Settings:
    """Devuelve una única instancia de ``Settings`` por proceso."""
    return Settings()
