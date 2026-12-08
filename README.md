# ai-service · Kit de práctica del Módulo 1

Este es el laboratorio **sin resolver**. La estructura, las dependencias, el script de
entrenamiento y los tests ya están; el código de `src/` tiene `TODO` que implementas sesión
por sesión. Los tests son la especificación: cuando los de una sesión pasan, sigues con la
siguiente.

La guía paso a paso y la referencia están en `docs/`; el notebook "antes del refactor" en `notebooks/`.

## Preparación (una sola vez)

```bash
uv sync                      # crea .venv con las versiones exactas de uv.lock
git init && git add -A && git commit -m "chore: kit de práctica inicial"
uv run pytest -m "not slow"  # casi todo falla: es el punto de partida
```

`tests/unit/test_contratos.py` ya pasa porque no depende de tu código: úsalo como ejemplo
de test de contrato.

## Cómo trabajar

Sigue `docs/Guia-paso-a-paso.md` (la pestaña "Guía paso a paso" del doc). Cada sesión trae el
concepto, un ejemplo resuelto, tu turno con pistas, el checkpoint exacto y el commit de cierre.
`docs/Modulo-1-Software-Engineering-para-AI.md` es la referencia de cada tema.

Reglas:

- No abras la solución (`ai-service-modulo-1.zip`) antes de que tus tests pasen.
- Regla de los 20 minutos: si llevas 20 minutos atascado en un `TODO`, mira solo ese archivo
  de la solución, ciérralo y escríbelo de memoria.
- No modifiques los tests existentes; en la Sesión 5 agregas los tuyos.

## Ruta por sesión

| Sesión | Implementas | Checkpoint |
| --- | --- | --- |
| 1 | `domain/ports.py` y el inventario del notebook en `NOTAS.md` | `uv run ty check src/ai_service/domain` |
| 2 | `training.py` | `uv run pytest tests/unit/test_training.py` → 3 passed |
| 3 | `FakeLLMClient`, `adapters/classifier.py`, `services/` | los 3 archivos de tests de la sesión → 20 passed |
| 4 | `[tool.ruff]` en `pyproject.toml` y `.pre-commit-config.yaml` | `uv run pre-commit run --all-files` → todo Passed |
| 5 | `tests/unit/test_propios.py` (6+ tests, `xfail` para lo pendiente) | ninguno en FAILED ni ERROR |
| 6 | `config.py`, `logging_config.py`, `adapters/retry.py`, `HttpLLMClient`, `build_llm` | `uv run pytest tests/unit` → 34 passed + los tuyos |
| 7 | `api/schemas.py`, `api/main.py` | `uv run pytest -m "not slow"` → 50 passed + los tuyos |
| 8 | `.github/workflows/ci.yml`, repo en GitHub, `main` protegida | CI en verde |

## Modo libre (más difícil)

Si quieres practicar sin andamios, crea un repo vacío y usa solo el notebook y la clase.
Al terminar, copia la carpeta `tests/` de este kit a tu repo y córrela. Si respetaste los
nombres de la clase, los tests deberían pasar; donde fallen por un nombre distinto, verás
en qué tu contrato se apartó del de la clase.
