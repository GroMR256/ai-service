# Módulo 1 — Software Engineering para AI
 
Guía de estudio AI Engineer · 7 de diciembre de 2026

## Ficha del módulo

Al terminar este módulo podrás convertir un notebook de ML o LLM en un paquete Python tipado, probado y expuesto como API, con CI que valida cada cambio. Ese repositorio es la base que los módulos 2 a 8 despliegan, escalan y observan.

| Elemento | Detalle |
| --- | --- |
| Duración | 2 semanas · \~18 h en 8 sesiones de 2–2,5 h |
| Prerrequisitos | Python intermedio (funciones, clases, pandas, scikit-learn), Git básico, terminal |
| Entregable | Repositorio `ai-service`: paquete, API FastAPI, tests con cobertura ≥ 80 %, pre-commit y CI en verde |
| Herramientas | Python 3.13/3.14, uv, Ruff, ty, pytest, FastAPI, Pydantic v2, structlog, tenacity, GitHub Actions |

### Objetivos de aprendizaje

1. Estructurar un proyecto Python con `src/` layout y `pyproject.toml`.
2. Gestionar dependencias reproducibles con uv y lockfile.
3. Diseñar en capas, con interfaces que permitan cambiar de modelo o de proveedor LLM sin tocar la API.
4. Automatizar formato, lint y tipos en el editor, en pre-commit y en CI.
5. Escribir tests unitarios, de integración, de contrato y de modelo para componentes de ML y LLM.
6. Exponer un modelo como API con validación de entrada y salida y manejo de errores.
7. Configurar por entorno, registrar logs estructurados y tolerar fallas de servicios externos.

### Cómo se conecta con el resto de la guía

| Módulo | Qué reutiliza del Módulo 1 |
| --- | --- |
| 2. Cloud Computing & GCP | Configuración por variables de entorno y secretos, listos para Secret Manager |
| 3. Docker & Containerization | El repo `ai-service` se containeriza tal cual con `pyproject.toml` + `uv.lock` |
| 4. Cloud Architecture & IaC | Separación entre código y configuración, aplicada luego a Terraform |
| 5. AI Infrastructure & Model Serving | La API FastAPI y la capa de adaptadores del modelo |
| 6. Kubernetes & Distributed Systems | Endpoint `/health`, logs estructurados, arranque y apagado limpios |
| 7. MLOps, LLMOps & Observability | Tests, CI y logging estructurado como punto de partida |
| 8. Production AI Architecture | Arquitectura en capas y patrones de diseño |

## Por qué Software Engineering para AI

En un sistema de AI en producción, el modelo es una fracción pequeña del código: el resto es configuración, datos, serving, pruebas y monitoreo. Sculley et al. (Google, 2015) llamaron a ese resto la "deuda técnica oculta" de ML, y es lo que este módulo te enseña a controlar.

### Del notebook al sistema

| Aspecto | Notebook | Sistema en producción |
| --- | --- | --- |
| Ejecución | Celdas en cualquier orden, estado oculto | Un punto de entrada, resultado determinista |
| Dependencias | `pip install` sueltos | Declaradas en `pyproject.toml` y fijadas en `uv.lock` |
| Configuración | Rutas y parámetros escritos en el código | Variables de entorno validadas al arrancar |
| Calidad | Revisión visual de outputs | Tests automáticos y CI en cada cambio |
| Errores | Aparecen en pantalla | Se registran, se reintentan o se alertan |
| Consumidores | Tú | Otros servicios, usuarios y agentes |

### Qué cambia cuando hay LLMs

- **Salidas no deterministas:** los tests verifican estructura y propiedades, no texto exacto.
- **Dependencia de APIs externas:** latencia, rate limits, costo por token y caídas exigen timeouts, reintentos y fallback.
- **Prompts como código:** se versionan, se revisan en PR y se prueban como cualquier función.
- **Contratos estrictos:** pides salida estructurada y la validas con Pydantic antes de usarla.

### Tres principios que guían el módulo

1. **Reproducibilidad:** el mismo commit produce el mismo resultado en tu laptop, en CI y en la nube.
2. **Separación de responsabilidades:** la API no sabe qué modelo hay detrás; el modelo no sabe que existe una API.
3. **Feedback rápido:** los errores se detectan en segundos (editor, pre-commit), no en producción.

Si ya usas Kedro, aplicas parte de esto: estructura fija, configuración separada y pipelines. Este módulo te da los principios para cualquier proyecto, incluidos servicios en línea y agentes, donde Kedro no es la herramienta.

## Bloque 1 — Python profesional: estructura, tipado y empaquetado

Un proyecto profesional se instala como paquete, declara todo en `pyproject.toml` y usa tipos en cada función pública. Con eso, los tests prueban exactamente lo que se despliega.

### Estructura con `src/` layout

```text
ai-service/
├── pyproject.toml          # metadata, dependencias y config de herramientas
├── uv.lock                 # versiones exactas (se commitea)
├── .python-version
├── .env.example            # variables requeridas, sin secretos
├── .pre-commit-config.yaml
├── scripts/
│   └── train.py            # entrena y guarda artifacts/model.joblib
├── src/
│   └── ai_service/
│       ├── __init__.py
│       ├── config.py       # settings validados
│       ├── domain/         # entidades, reglas y errores (sin I/O)
│       ├── services/       # casos de uso
│       ├── adapters/       # modelo ML, cliente LLM, storage
│       └── api/            # FastAPI: rutas y esquemas
├── tests/
│   ├── unit/
│   └── integration/
├── notebooks/              # exploración; src/ nunca los importa
└── .github/workflows/ci.yml
```

El directorio `src/` obliga a instalar el paquete para importarlo. Así evitas que un test pase solo porque Python encontró un archivo suelto en la carpeta actual.

### `pyproject.toml` mínimo

```toml
[project]
name = "ai-service"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "fastapi[standard]>=0.115",
    "pydantic>=2.11",
    "pydantic-settings>=2.6",
    "scikit-learn>=1.5",
    "httpx>=0.27",
    "structlog>=24.1",
    "tenacity>=9.0",
]

[dependency-groups]
dev = ["pytest>=8", "pytest-cov>=5", "ruff", "ty>=1.0", "pre-commit>=4", "respx"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

Cualquier backend PEP 517 sirve (hatchling, uv\_build); lo importante es que el paquete sea instalable.

### Tipado

Usa la sintaxis moderna (`list[str]`, `X | None`) y tipa toda frontera pública. Un `Protocol` define una interfaz sin herencia: cualquier clase con esos métodos la cumple.

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Prediction:
    label: str
    score: float


class Classifier(Protocol):
    def predict(self, texts: list[str]) -> list[Prediction]: ...
```

### `dataclass` o Pydantic

| Usa | Cuándo | Ejemplo |
| --- | --- | --- |
| `dataclass` | Datos internos ya confiables, sin validación | `Prediction` dentro del dominio |
| Pydantic `BaseModel` | Datos que cruzan una frontera: API, LLM, archivos | Request y response de la API; salida estructurada de un LLM |
| `pydantic-settings` | Configuración leída del entorno | Clase `Settings` del Bloque 6 |

### Ejercicio 1

Toma uno de tus notebooks de entrenamiento y marca tres cosas: lógica que debería ser función, constantes escritas en el código y lectura o escritura de archivos mezclada con cálculos. Convierte tres celdas en funciones tipadas dentro de `src/`.

## Bloque 2 — Dependencias y entornos reproducibles con uv

uv reemplaza pip, venv, pip-tools y pyenv con un solo binario. Su `uv.lock` garantiza que tu laptop, CI y la imagen Docker del Módulo 3 instalen exactamente las mismas versiones.

### Comandos esenciales

| Tarea | Comando |
| --- | --- |
| Crear un proyecto empaquetado | `uv init --package ai-service` |
| Fijar la versión de Python | `uv python pin 3.13` |
| Agregar una dependencia | `uv add httpx` |
| Agregar una dependencia de desarrollo | `uv add --dev pytest` |
| Migrar un `requirements.txt` | `uv add -r requirements.txt` |
| Sincronizar el entorno con el lock | `uv sync` (en CI: `uv sync --locked`) |
| Ejecutar dentro del entorno | `uv run pytest` |
| Usar una herramienta sin instalarla | `uvx ruff check` |
| Actualizar una sola dependencia | `uv lock --upgrade-package pydantic` |

### Reglas de reproducibilidad

- Commitea `uv.lock` y `.python-version`; nunca `.venv/`.
- En `pyproject.toml` declara rangos (`>=`); el lock fija las versiones exactas.
- En CI usa `uv sync --locked`: falla si alguien cambió dependencias sin actualizar el lock.
- Separa grupos: `dev` para tests y lint; extras opcionales para dependencias pesadas (por ejemplo `torch`) que no todos los entornos necesitan.
- Librerías en versión `0.x` (FastAPI, por ejemplo) pueden romper compatibilidad en un cambio menor. El lock te protege; actualiza a propósito, no por accidente.

### Qué versión de Python usar

[Python 3.15](https://python.org/downloads/release/python-3150/) salió el 9 de octubre de 2026. Para proyectos de ML, usa 3.13 o 3.14 y sube a 3.15 cuando tus librerías críticas (PyTorch, scikit-learn, SDKs de nube) publiquen wheels para esa versión.

### Ejercicio 2

Migra un proyecto que use `requirements.txt`: `uv init`, `uv add -r requirements.txt`, `uv sync`. Borra `.venv/`, vuelve a sincronizar y anota cuánto tarda frente a `pip install`.

## Bloque 3 — Diseño de código para sistemas de AI

Un buen diseño hace que cambiar de modelo, de proveedor LLM o de base de datos toque un solo archivo. Se logra con capas, interfaces pequeñas y dependencias inyectadas desde afuera.

### Capas y sus límites

| Capa | Responsabilidad | Nunca debe |
| --- | --- | --- |
| `api/` | Validar el request, llamar al servicio, serializar la respuesta | Contener lógica de negocio ni cargar modelos |
| `services/` | Casos de uso: orquestar dominio y adaptadores | Saber de HTTP ni de un proveedor concreto |
| `domain/` | Entidades, reglas y errores propios | Hacer I/O (red, disco, base de datos) |
| `adapters/` | Hablar con el mundo: modelo, LLM, storage | Decidir reglas de negocio |

Las dependencias apuntan hacia adentro: `api` → `services` → `domain`. Los adaptadores implementan interfaces que define el núcleo, no al revés.

### SOLID aplicado a AI

| Principio | En un sistema de AI |
| --- | --- |
| S — Responsabilidad única | `FeatureBuilder` no entrena; `Trainer` no sube archivos a GCS |
| O — Abierto/cerrado | Un nuevo proveedor LLM es una clase nueva, sin editar las existentes |
| L — Sustitución de Liskov | Todo `Classifier` devuelve `list[Prediction]` con la misma semántica |
| I — Segregación de interfaces | `Embedder` y `Generator` separados; un modelo local no implementa lo que no usa |
| D — Inversión de dependencias | El servicio recibe un `LLMClient` (Protocol), no importa el SDK del proveedor |

### Patrones que más usarás

- **Adapter:** envuelve un SDK externo (OpenAI, Anthropic, Vertex AI) tras tu propia interfaz.
- **Strategy:** intercambia algoritmos en runtime, por ejemplo la estrategia de chunking de un RAG.
- **Factory:** construye el adaptador correcto según la configuración.
- **Repository:** aísla el acceso a datos (BigQuery, Postgres) del dominio.

### Ejemplo: interfaz, adaptadores y factory

```python
# src/ai_service/domain/ports.py
from typing import Protocol


class LLMClient(Protocol):
    def complete(self, prompt: str, *, max_tokens: int = 512) -> str: ...
```

```python
# src/ai_service/adapters/llm.py
import httpx

from ai_service.config import Settings
from ai_service.domain.ports import LLMClient


class HttpLLMClient:
    """Adapter: traduce nuestra interfaz a la API HTTP de un proveedor (endpoint ilustrativo)."""

    def __init__(self, base_url: str, api_key: str, model: str, timeout_s: float = 30.0) -> None:
        self._client = httpx.Client(
            base_url=base_url,
            timeout=timeout_s,
            headers={"Authorization": f"Bearer {api_key}"},
        )
        self._model = model

    def complete(self, prompt: str, *, max_tokens: int = 512) -> str:
        payload = {"model": self._model, "prompt": prompt, "max_tokens": max_tokens}
        resp = self._client.post("/v1/complete", json=payload)
        resp.raise_for_status()
        return resp.json()["text"]


class FakeLLMClient:
    """Doble de prueba: respuestas deterministas y registro de llamadas."""

    def __init__(self, reply: str = "ok") -> None:
        self.reply = reply
        self.calls: list[str] = []

    def complete(self, prompt: str, *, max_tokens: int = 512) -> str:
        self.calls.append(prompt)
        return self.reply


def build_llm(settings: Settings) -> LLMClient:
    """Factory: el único lugar que decide qué implementación se usa."""
    if settings.llm_provider == "fake":
        return FakeLLMClient()
    return HttpLLMClient(
        settings.llm_base_url,
        settings.llm_api_key.get_secret_value(),
        settings.llm_model,
    )
```

### Ejemplo: servicio con dependencia inyectada

```python
# src/ai_service/services/summarizer.py
from ai_service.domain.ports import LLMClient

PROMPT = "Resume el siguiente texto en máximo {max_words} palabras:\n\n{text}"


class Summarizer:
    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    def summarize(self, text: str, max_words: int = 80) -> str:
        if not text.strip():
            raise ValueError("El texto está vacío")
        prompt = PROMPT.format(max_words=max_words, text=text)
        return self._llm.complete(prompt).strip()
```

`Summarizer` no sabe si habla con un proveedor real o con `FakeLLMClient`. Por eso se prueba sin red y se cambia de proveedor editando solo la factory.

### Antipatrones a evitar

- **God notebook o god class:** un archivo que carga datos, entrena, evalúa y sirve.
- **Trabajo en import time:** cargar el modelo o abrir conexiones al importar un módulo.
- **Herencia profunda:** prefiere composición y `Protocol`.
- **Abstracción prematura:** crea la interfaz cuando tengas dos implementaciones reales o un test que la necesite.

### Ejercicio 3

Define el `Protocol` `Classifier` del Bloque 1 e implementa dos adaptadores: uno con un modelo scikit-learn y otro con reglas de palabras clave. El servicio que los usa no debe cambiar al alternar entre ellos.

![ai-service · 4 capas, adaptadores y sistemas externos](arquitectura-capas.png)

La API y los servicios solo conocen los Protocols del dominio: cambiar de proveedor LLM o de modelo es elegir otro adaptador en la factory.

## Bloque 4 — Calidad de código automatizada

Formato, lint y tipos se verifican solos en tres puntos: el editor al guardar, pre-commit antes de cada commit y CI antes de cada merge. Nadie discute estilo en un code review.

### Herramientas

| Función | Recomendada | Alternativa |
| --- | --- | --- |
| Formato | `ruff format` | Black |
| Lint | `ruff check` | Flake8 + isort + pyupgrade |
| Tipos | ty | mypy, Pyright |
| Hooks de Git | pre-commit | prek |

[ty 1.0.0](https://newreleases.io/project/pypi/ty/release/1.0.0), el type checker de Astral, salió el 1 de diciembre de 2026 como primera versión estable recomendada para producción. Usa el mismo ecosistema que uv y Ruff; mypy sigue siendo válido si tu equipo ya lo usa.

### Configuración de Ruff en `pyproject.toml`

```toml
[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
# E/F: errores básicos · I: orden de imports · B: bugs comunes · UP: sintaxis moderna
# SIM: simplificaciones · N: nombres · RUF: reglas de Ruff · PL: Pylint
select = ["E", "F", "I", "B", "UP", "SIM", "N", "RUF", "PL"]
ignore = ["PLR0913"]  # demasiados argumentos: común en funciones de entrenamiento

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["PLR2004"]  # números mágicos aceptables en asserts
```

### `.pre-commit-config.yaml`

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: vX.Y.Z  # pre-commit autoupdate pone la última
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: vX.Y.Z
    hooks:
      - id: check-yaml
      - id: end-of-file-fixer
      - id: check-added-large-files  # evita commitear modelos y datasets
        args: [--maxkb=1024]
      - id: detect-private-key
  - repo: local
    hooks:
      - id: ty
        name: ty
        entry: uv run ty check src
        language: system
        types: [python]
        pass_filenames: false
```

Instalación: `uv run pre-commit install` y luego `uv run pre-commit autoupdate` para fijar las últimas versiones de cada hook.

### Adopción gradual de tipos

1. Empieza por `src/`; deja `tests/` y `scripts/` para después.
2. Tipa primero las fronteras: funciones públicas, esquemas y adaptadores.
3. Si debes silenciar un error, usa un comentario `# ty: ignore[regla]` con el motivo al lado.

### Ejercicio 4

Activa la configuración de Ruff anterior sobre un proyecto existente y corrige hasta cero errores. Anota las tres reglas que más saltaron y qué bug o mala práctica evitaba cada una.

## Bloque 5 — Testing para sistemas de AI

Un sistema de AI se prueba en cinco niveles: unitario, integración, datos, modelo y comportamiento del LLM. Los dos primeros son deterministas y rápidos; los últimos verifican umbrales y propiedades, no valores exactos.

| Nivel | Qué verifica | Ejemplo | Cuándo corre |
| --- | --- | --- | --- |
| Unitario | Una función o clase aislada | `Summarizer` con `FakeLLMClient` | Cada commit (< 10 s) |
| Integración | Componentes reales juntos | API + servicio con `TestClient` | Cada PR |
| Datos | Esquema y supuestos de los datos | Sin nulos en `edad`; rango 18–99 | Antes de entrenar o servir |
| Modelo | Calidad mínima acordada | F1 macro ≥ baseline en un set fijo | CI de entrenamiento |
| LLM / evals | Propiedades de la salida | JSON válido, ≤ 80 palabras, sin datos personales | Al cambiar un prompt o de modelo |

El paper [The ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/) (Google, 2017) propone 28 pruebas y monitoreos para medir qué tan listo está un sistema de ML para producción.

### Configuración de pytest

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra --strict-markers"
markers = ["slow: tests lentos (entrenamiento, evals de LLM)"]
```

### Tests unitarios con fixtures y parametrize

```python
# tests/unit/test_summarizer.py
import pytest

from ai_service.adapters.llm import FakeLLMClient
from ai_service.services.summarizer import Summarizer


@pytest.fixture
def llm() -> FakeLLMClient:
    return FakeLLMClient(reply="  Resumen corto.  ")


def test_summarize_limpia_espacios(llm: FakeLLMClient) -> None:
    assert Summarizer(llm).summarize("texto largo") == "Resumen corto."


def test_prompt_incluye_limite_de_palabras(llm: FakeLLMClient) -> None:
    Summarizer(llm).summarize("texto", max_words=50)
    assert "50 palabras" in llm.calls[0]


@pytest.mark.parametrize("texto", ["", "   ", "\n"])
def test_texto_vacio_falla(llm: FakeLLMClient, texto: str) -> None:
    with pytest.raises(ValueError):
        Summarizer(llm).summarize(texto)
```

### Test de contrato para salidas estructuradas de un LLM

```python
# tests/unit/test_contratos.py
from typing import Literal

import pytest
from pydantic import BaseModel, Field, ValidationError


class Clasificacion(BaseModel):
    categoria: Literal["reclamo", "consulta", "venta"]
    confianza: float = Field(ge=0, le=1)


def test_salida_valida_se_acepta() -> None:
    salida = Clasificacion.model_validate_json('{"categoria": "reclamo", "confianza": 0.9}')
    assert salida.categoria == "reclamo"


def test_salida_invalida_se_rechaza() -> None:
    with pytest.raises(ValidationError):
        Clasificacion.model_validate_json('{"categoria": "otro", "confianza": 1.4}')
```

### Test de modelo con umbral

```python
# tests/integration/test_modelo.py
import pytest
from sklearn.metrics import f1_score


@pytest.mark.slow
def test_modelo_supera_baseline(modelo_entrenado, datos_validacion) -> None:
    X, y = datos_validacion  # fixtures definidas en conftest.py
    f1 = f1_score(y, modelo_entrenado.predict(X), average="macro")
    assert f1 >= 0.70  # baseline acordado; documenta de dónde sale
```

### Reglas

- Ningún test unitario llama a una API de pago ni a la red: usa fakes, o `respx` para simular `httpx`.
- Simula en la frontera (adaptadores), nunca dentro de tu lógica.
- Si la interfaz es tuya, prefiere un fake simple a `unittest.mock`: es más legible y lo valida el type checker.
- Fija semillas y versiona datos de prueba pequeños en `tests/fixtures/`.
- Comando diario: `uv run pytest -m "not slow" --cov=ai_service --cov-report=term-missing`.

### Ejercicio 5

Escribe tests para el `Summarizer` y para una función de feature engineering de tu notebook. Llega a ≥ 80 % de cobertura en `services/` y `domain/` sin que ningún test toque la red.

## Bloque 6 — Configuración, logging y manejo de errores

La configuración vive en variables de entorno y se valida al arrancar. Los logs son JSON estructurado, y cada llamada externa tiene timeout, reintentos acotados y un error propio que la API sabe traducir.

### Configuración con pydantic-settings

```python
# src/ai_service/config.py
from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AI_", env_file=".env", extra="ignore")

    env: Literal["local", "dev", "prod"] = "local"
    log_level: str = "INFO"
    llm_provider: Literal["fake", "http"] = "fake"
    llm_base_url: str = "https://api.example.com"
    llm_api_key: SecretStr = SecretStr("")
    llm_model: str = "modelo-x"
    model_path: str = "artifacts/model.joblib"


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

Con `env_prefix="AI_"`, la variable `AI_LLM_PROVIDER=http` cambia el proveedor sin tocar código. Si un valor es inválido, el servicio falla al arrancar, no a mitad de un request.

- Sigue [The Twelve-Factor App](https://12factor.net/es/): la misma imagen corre en dev y prod; solo cambia el entorno.
- `.env` solo existe en local y está en `.gitignore`; `.env.example` documenta cada variable.
- `SecretStr` evita que una clave aparezca al imprimir o loguear `Settings`.
- En GCP los secretos vendrán de Secret Manager (Módulo 2), sin cambiar esta clase.

### Logging estructurado con structlog

```python
# src/ai_service/logging_config.py
import logging

import structlog


def configure_logging(level: str = "INFO") -> None:
    logging.basicConfig(level=level, format="%(message)s")
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
    )


log = structlog.get_logger()
log.info("resumen_generado", modelo="modelo-x", latencia_ms=842, tokens_salida=96)
# {"modelo": "modelo-x", "latencia_ms": 842, "tokens_salida": 96, "event": "resumen_generado", "level": "info", ...}
```

| Loguea siempre | Nunca loguees |
| --- | --- |
| `request_id`, latencia, código de respuesta | Claves, tokens o `Settings` completos |
| Versión de modelo y de prompt | Datos personales de clientes |
| Tokens usados y costo estimado | Prompts completos con datos sensibles |
| Errores con su tipo y contexto | Tracebacks como texto suelto, sin estructura |

### Errores propios y reintentos con tenacity

```python
# src/ai_service/domain/errors.py
class LLMUnavailableError(Exception):
    """El proveedor LLM no respondió después de los reintentos."""
```

```python
# src/ai_service/adapters/retry.py
import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential_jitter

REINTENTABLES = {429, 500, 502, 503, 504}


def es_transitorio(exc: BaseException) -> bool:
    if isinstance(exc, httpx.TimeoutException | httpx.ConnectError):
        return True
    return isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code in REINTENTABLES


con_reintentos = retry(
    retry=retry_if_exception(es_transitorio),
    stop=stop_after_attempt(3),
    wait=wait_exponential_jitter(initial=1, max=10),
    reraise=True,
)
```

En `HttpLLMClient` decora con `@con_reintentos` el método que hace el POST, y en `complete` captura `httpx.HTTPError` para relanzarla como `LLMUnavailableError`. Así el servicio y la API nunca ven excepciones de `httpx`.

- Reintenta solo errores transitorios: timeouts, 429 y 5xx. Un 400 o 401 no se arregla reintentando.
- Todo cliente HTTP tiene timeout explícito.
- Nunca escribas `except Exception: pass`; captura lo específico y relanza con `from exc`.

### Ejercicio 6

Agrega `Settings`, logging JSON y reintentos a `HttpLLMClient`. Prueba con `respx` que un 503 seguido de un 200 devuelve el texto, y que tres 503 seguidos terminan en `LLMUnavailableError`. En los tests, quita la espera entre intentos con `wait_none()` de tenacity para que corran en milisegundos.

## Bloque 7 — APIs con FastAPI y Pydantic

FastAPI convierte modelos Pydantic en validación automática, errores 422 claros y documentación OpenAPI en `/docs`. Desde la versión 0.128 [requiere Pydantic v2](https://fastapi.tiangolo.com/how-to/migrate-from-pydantic-v1-to-pydantic-v2/), así que todo el módulo usa v2.

### Esquemas: el contrato de la API

```python
# src/ai_service/api/schemas.py
from pydantic import BaseModel, Field


class SummarizeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)  # el límite también controla costo en tokens
    max_words: int = Field(default=80, ge=10, le=300)


class SummarizeResponse(BaseModel):
    summary: str
    model: str
```

### Aplicación: lifespan, dependencias y middleware

```python
# src/ai_service/api/main.py
import time
import uuid
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Annotated

import structlog
from fastapi import Depends, FastAPI, HTTPException, Request, Response

from ai_service.adapters.llm import build_llm
from ai_service.api.schemas import SummarizeRequest, SummarizeResponse
from ai_service.config import get_settings
from ai_service.domain.errors import LLMUnavailableError
from ai_service.logging_config import configure_logging
from ai_service.services.summarizer import Summarizer

log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    app.state.llm = build_llm(settings)  # una vez al arrancar, no en cada request
    yield
    # aquí se cierran clientes y conexiones


app = FastAPI(title="ai-service", version="0.1.0", lifespan=lifespan)


@app.middleware("http")
async def contexto_de_request(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    structlog.contextvars.clear_contextvars()
    request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
    structlog.contextvars.bind_contextvars(request_id=request_id)
    inicio = time.perf_counter()
    response = await call_next(request)
    latencia_ms = round((time.perf_counter() - inicio) * 1000)
    log.info("request", path=request.url.path, status=response.status_code, latencia_ms=latencia_ms)
    return response


def get_summarizer(request: Request) -> Summarizer:
    return Summarizer(request.app.state.llm)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/summaries", response_model=SummarizeResponse)
def summarize(
    body: SummarizeRequest,
    summarizer: Annotated[Summarizer, Depends(get_summarizer)],
) -> SummarizeResponse:
    try:
        summary = summarizer.summarize(body.text, max_words=body.max_words)
    except LLMUnavailableError as exc:
        raise HTTPException(status_code=503, detail="Proveedor LLM no disponible") from exc
    return SummarizeResponse(summary=summary, model=get_settings().llm_model)
```

Para levantarla: `uv run fastapi dev src/ai_service/api/main.py` y abre `http://127.0.0.1:8000/docs`.

### Test de integración con dependencias sustituidas

```python
# tests/integration/test_api.py
from fastapi.testclient import TestClient

from ai_service.adapters.llm import FakeLLMClient
from ai_service.api.main import app, get_summarizer
from ai_service.services.summarizer import Summarizer


def test_summaries_ok() -> None:
    app.dependency_overrides[get_summarizer] = lambda: Summarizer(FakeLLMClient("Resumen."))
    try:
        with TestClient(app) as client:
            r = client.post("/v1/summaries", json={"text": "hola mundo"})
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 200
    assert r.json()["summary"] == "Resumen."


def test_texto_vacio_devuelve_422() -> None:
    with TestClient(app) as client:
        r = client.post("/v1/summaries", json={"text": ""})
    assert r.status_code == 422
```

### `def` o `async def`

| Usa | Cuándo | Cuidado |
| --- | --- | --- |
| `def` | Llamas código bloqueante: scikit-learn, SDKs síncronos | FastAPI lo corre en un threadpool; es la opción segura por defecto |
| `async def` | Todo lo que llamas adentro es awaitable (`httpx.AsyncClient`) | Un `model.predict` pesado o un `time.sleep` adentro bloquea todo el servidor |
| Servicio de serving aparte | Inferencia pesada en CPU o GPU | Se ve en el Módulo 5 |

### Códigos de respuesta

| Código | Significa | Ejemplo |
| --- | --- | --- |
| 200 | Éxito | Resumen generado |
| 422 | El request no cumple el esquema | `text` vacío o `max_words` = 1000 |
| 503 | Una dependencia externa no está disponible | El proveedor LLM falló tras los reintentos |
| 500 | Bug en tu código | Siempre debe terminar en un test nuevo |

Versiona las rutas (`/v1/...`) desde el primer día y declara `response_model` en cada endpoint. El endpoint `/health` lo usará Kubernetes en el Módulo 6.

### Ejercicio 7

Agrega `POST /v1/classifications`: el modelo se carga en el `lifespan` desde `model_path` y se expone tras el `Protocol` `Classifier`. Escribe un test que use un clasificador fake y otro, sobre /v1/summaries, que fuerce `LLMUnavailableError` y espere un 503.

## Bloque 8 — Git, code review y CI con GitHub Actions

Cada cambio entra por un pull request pequeño que CI valida (formato, lint, tipos y tests) antes de que una persona lo revise. Así la revisión se concentra en el diseño, no en el estilo.

### Flujo de trabajo

1. Rama corta desde `main` con nombre descriptivo: `feat/summaries-endpoint`.
2. Commits pequeños con [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/): `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`.
3. PR de menos de \~400 líneas, con qué cambia, por qué y cómo probarlo.
4. CI en verde y una aprobación; luego squash merge.
5. Borrar la rama.

### Qué nunca va a Git en un proyecto de AI

```text
# .gitignore (extracto)
.venv/
.env
__pycache__/
.ipynb_checkpoints/
data/
artifacts/
*.joblib
*.pkl
mlruns/
```

Modelos y datasets van a un bucket o a un registro de modelos (módulos 2 y 7). Limpia los outputs de los notebooks antes de commitearlos, por ejemplo con `nbstripout`.

### Checklist de code review

- ¿El cambio hace una sola cosa y el título del PR la describe?
- ¿Hay tests que fallarían si el cambio se revierte?
- ¿La lógica nueva está en la capa correcta (nada de negocio en `api/`)?
- ¿Las llamadas externas tienen timeout, reintentos y error propio?
- ¿Algún log expone secretos o datos personales?
- ¿Cambió un prompt? ¿Se versionó y se corrieron las evals?

### Pipeline de CI

```yaml
# .github/workflows/ci.yml
name: CI

on:
  pull_request:
  push:
    branches: [main]

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: astral-sh/setup-uv@v7
        with:
          enable-cache: true
      - name: Instalar dependencias exactas del lock
        run: uv sync --locked
      - name: Formato
        run: uv run ruff format --check .
      - name: Lint
        run: uv run ruff check .
      - name: Tipos
        run: uv run ty check src
      - name: Tests
        run: uv run pytest -m "not slow" --cov=ai_service --cov-fail-under=80
```

`setup-uv` lee `.python-version` y uv instala esa versión de Python si falta. Activa Dependabot o Renovate para que las versiones de las acciones (`@v6`, `@v7`) se actualicen solas.

### Ejercicio 8

Sube el repo a GitHub, protege `main` (PR obligatorio y CI en verde) y abre un PR que rompa a propósito un test. Confirma que el merge queda bloqueado, corrígelo y haz squash merge.

## Laboratorio integrador: de notebook a servicio de AI

Construirás `ai-service`, un servicio con dos capacidades: clasificar textos con un modelo scikit-learn y resumirlos con un LLM. En el Módulo 3 lo empaquetarás en Docker sin cambiar una línea de código.

### Enunciado

Partes de un notebook que entrena un clasificador TF-IDF + LogisticRegression sobre 3 categorías de [20 Newsgroups](https://scikit-learn.org/stable/datasets/real_world.html#the-20-newsgroups-text-dataset) (`fetch_20newsgroups` de scikit-learn) y que llama a un LLM para resumir. Usa un dataset público: no pongas datos de clientes reales en un repositorio personal.

### Pasos

1. **Inventario:** lista en el README qué hace cada celda del notebook y qué constantes usa.
2. **Scaffold:** `uv init --package ai-service`, estructura `src/`, `.python-version`, `.env.example`.
3. **Entrenamiento como script:** `scripts/train.py` entrena con semilla fija y guarda `artifacts/model.joblib` y `artifacts/metrics.json`.
4. **Dominio:** `Prediction`, `Classifier` (Protocol) y `LLMUnavailableError`.
5. **Adaptadores:** `SklearnClassifier`, `HttpLLMClient` con reintentos y `FakeLLMClient`, más la factory `build_llm`.
6. **Servicios:** `Summarizer` y `TextClassifier`, ambos con dependencias inyectadas.
7. **API:** `POST /v1/classifications`, `POST /v1/summaries`, `GET /health`, con middleware de `request_id` y latencia.
8. **Tests:** unitarios, de contrato, de integración y uno de modelo marcado `slow`.
9. **Calidad y CI:** Ruff, ty, pre-commit y el workflow del Bloque 8.
10. **README:** instalar, entrenar, levantar, probar y 3–5 decisiones de diseño.

### Entregables

- [ ] Repo con `src/` layout, `pyproject.toml`, `uv.lock` y `.python-version`
- [ ] `scripts/train.py` que genera el modelo y sus métricas de forma reproducible
- [ ] Clasificador y cliente LLM detrás de `Protocol`, con implementación fake
- [ ] Tres endpoints documentados en `/docs`
- [ ] Configuración con pydantic-settings y `.env.example`
- [ ] Logs JSON con `request_id`, latencia y versión de modelo
- [ ] Cobertura ≥ 80 % y ningún test que toque la red
- [ ] pre-commit activo y CI en verde en `main`
- [ ] README que permite levantar el servicio en menos de 10 minutos

### Rúbrica de evaluación

| Criterio | Peso | Logrado cuando |
| --- | --- | --- |
| Diseño | 25 % | Cambiar `AI_LLM_PROVIDER` de `fake` a `http` no toca la API ni los servicios |
| Testing | 25 % | Cobertura ≥ 80 %; los tests corren sin red en menos de 10 s |
| Estructura y empaquetado | 15 % | `uv sync && uv run pytest` funciona en un clon limpio |
| API | 15 % | Responde 422 y 503 donde corresponde; `/docs` documenta todo |
| Calidad y CI | 10 % | Ruff y ty sin errores; CI en verde |
| Documentación | 10 % | Otra persona levanta el servicio solo con el README |

### Retos opcionales

- Versión `async` del cliente con `httpx.AsyncClient` y endpoints `async def`.
- Salida estructurada: el LLM devuelve JSON que validas con Pydantic; si falla la validación, reintenta una vez con el error en el prompt.
- Probar `uv check`, el comando experimental de uv que prepara el entorno y ejecuta ty en un solo paso.

## Plan de estudio: 2 semanas, 8 sesiones

Cuatro sesiones por semana suman \~18 horas; cada sesión cubre un bloque y avanza un paso del laboratorio, así que al final de la sesión 8 el repo está completo.

| Sesión | Semana | Teoría | Práctica en `ai-service` | Horas |
| --- | --- | --- | --- | --- |
| 1 | 1 | Por qué SE para AI + Bloque 1 | Ejercicio 1; inventario del notebook y estructura `src/` | 2 |
| 2 | 1 | Bloque 2 (uv) | Ejercicio 2; dependencias, lock y `scripts/train.py` | 2 |
| 3 | 1 | Bloque 3 (diseño) | Ejercicio 3; dominio, adaptadores y servicios | 2,5 |
| 4 | 1 | Bloque 4 (calidad) | Ejercicio 4; Ruff, ty y pre-commit | 2 |
| 5 | 2 | Bloque 5 (testing) | Ejercicio 5; tests unitarios y de contrato | 2,5 |
| 6 | 2 | Bloque 6 (config, logs, errores) | Ejercicio 6; `Settings`, structlog y reintentos | 2 |
| 7 | 2 | Bloque 7 (FastAPI) | Ejercicio 7; endpoints y tests de integración | 2,5 |
| 8 | 2 | Bloque 8 (Git y CI) | Ejercicio 8; CI en verde, README y autoevaluación | 2,5 |

Si una sesión se alarga, no saltes a la siguiente: termina primero el ejercicio, porque cada bloque usa el código del anterior.

## Autoevaluación

Responde sin mirar la clase; si fallas más de dos preguntas, repasa los bloques correspondientes antes de pasar al Módulo 2.

### Preguntas

1. ¿Qué error evita el `src/` layout que un layout plano no evita?
2. ¿Qué diferencia hay entre `uv sync` y `uv sync --locked`, y cuál usas en CI?
3. ¿Por qué `Summarizer` recibe un `LLMClient` en el constructor en vez de crear el cliente adentro?
4. ¿Cuándo usarías un `dataclass` y cuándo un `BaseModel` de Pydantic?
5. ¿Qué códigos HTTP reintentarías al llamar a un proveedor LLM y cuáles no?
6. ¿Cómo pruebas un componente cuya salida (texto de un LLM) no es determinista?
7. ¿Por qué el modelo se carga en el `lifespan` y no en cada request ni al importar el módulo?
8. ¿Qué pasa si haces `model.predict` pesado dentro de un endpoint `async def`?
9. ¿Qué tres cosas nunca deben aparecer en tus logs?
10. ¿Por qué un modelo `.joblib` no debe commitearse en Git y dónde va?

### Claves de respuesta

1. Que los tests importen el código del directorio actual en vez del paquete instalado, y pasen aunque el paquete esté roto.
2. `--locked` falla si `uv.lock` no coincide con `pyproject.toml`; en CI usas `--locked`.
3. Inversión de dependencias: permite inyectar un fake en tests y cambiar de proveedor desde la factory.
4. `dataclass` para datos internos confiables; Pydantic para datos que cruzan una frontera y deben validarse.
5. Reintentas timeouts, 429 y 5xx; no reintentas 400, 401, 403 ni 422.
6. Con fakes en tests unitarios y, para el LLM real, verificando propiedades: esquema válido, longitud y ausencia de datos sensibles.
7. Cargarlo por request añade latencia; cargarlo al importar ralentiza tests y herramientas y oculta errores de arranque.
8. Bloquea el event loop: ningún otro request avanza hasta que termina.
9. Secretos, datos personales y prompts completos con datos sensibles.
10. Infla el repositorio y no se versiona bien; va a un bucket o a un registro de modelos.

### Checklist de dominio

- [ ] Creo un proyecto nuevo con uv, `src/` layout y lockfile en menos de 10 minutos
- [ ] Explico las 4 capas y dónde va cada tipo de código
- [ ] Escribo un `Protocol`, un adaptador real y un fake para cualquier dependencia externa
- [ ] Configuro Ruff, ty y pre-commit desde cero
- [ ] Escribo tests unitarios, de contrato y de integración sin tocar la red
- [ ] Expongo un modelo con FastAPI con validación, errores correctos y `/health`
- [ ] Dejo un pipeline de CI que bloquea merges con tests rotos

## Recursos

Si solo lees uno, que sea *Architecture Patterns with Python*: cubre capas, Repository e inyección de dependencias con el mismo enfoque de esta clase.

### Libros y papers

| Recurso | Autor y año | Para qué bloque |
| --- | --- | --- |
| [Architecture Patterns with Python](https://www.cosmicpython.com/) (gratis en línea) | Percival y Gregory, 2020 | 3 y 5 |
| AI Engineering (O'Reilly) | Chip Huyen, 2025 | Visión general; evals de LLM |
| Designing Machine Learning Systems (O'Reilly) | Chip Huyen, 2022 | Contexto de sistemas de ML |
| Fluent Python, 2.ª ed. (O'Reilly) | Luciano Ramalho, 2022 | 1 |
| [Hidden Technical Debt in Machine Learning Systems](https://proceedings.neurips.cc/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) | Sculley et al., NeurIPS 2015 | Introducción |
| [The ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/) | Breck et al., IEEE Big Data 2017 | 5 |

### Documentación oficial

| Herramienta | Bloque |
| --- | --- |
| [uv](https://docs.astral.sh/uv/) | 2 |
| [Ruff](https://docs.astral.sh/ruff/) | 4 |
| [ty](https://docs.astral.sh/ty/) | 4 |
| [pre-commit](https://pre-commit.com/) | 4 |
| [pytest](https://docs.pytest.org/) | 5 |
| [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) | 6 |
| [structlog](https://www.structlog.org/) | 6 |
| [tenacity](https://tenacity.readthedocs.io/) | 6 |
| [The Twelve-Factor App](https://12factor.net/es/) | 6 |
| [FastAPI (en español)](https://fastapi.tiangolo.com/es/) | 7 |
| [Pydantic](https://docs.pydantic.dev/) | 1 y 7 |
| [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/) | 8 |
| [setup-uv para GitHub Actions](https://github.com/astral-sh/setup-uv) | 8 |

### Fuentes de versiones citadas

- [Python 3.15.0, python.org](https://python.org/downloads/release/python-3150/)
- [ty 1.0.0, notas de versión](https://newreleases.io/project/pypi/ty/release/1.0.0)
- [FastAPI: migrar de Pydantic v1 a v2](https://fastapi.tiangolo.com/how-to/migrate-from-pydantic-v1-to-pydantic-v2/)
