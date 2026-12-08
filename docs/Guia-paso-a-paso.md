# Guía paso a paso
 
Ocho sesiones para construir `ai-service` mientras aprendes las prácticas que separan un notebook de un sistema en producción. Cada sesión sigue el mismo ciclo: concepto, ejemplo resuelto, tu turno, checkpoint y commit.

## Cómo usar esta guía

Trabajas sobre el kit `ai-service-practica.zip`: cada sesión te enseña un concepto y luego lo aplicas en el código hasta que un comando de verificación sale en verde. El archivo `docs/Modulo-1-Software-Engineering-para-AI.md` (pestaña Referencia del doc) tiene el detalle de cada tema por si quieres profundizar.

### El ciclo de cada sesión

1. **Concepto:** qué es, por qué existe y qué problema real resuelve. Sin código todavía.
2. **Ejemplo resuelto:** una pieza completa explicada línea por línea. Escríbela tú, no la copies: tipear es parte del aprendizaje.
3. **Tu turno:** una pieza parecida, con pistas. La escribes sin mirar la solución.
4. **Checkpoint:** el comando y el resultado exacto que debes ver.
5. **Cierre:** un commit y dos preguntas para comprobar que entendiste.

### La ruta

| Sesión | Concepto central | Construyes | Checkpoint |
| --- | --- | --- | --- |
| 1 | Paquetes, `src/` layout y Protocols | `domain/ports.py` | ty sin errores en `domain/` |
| 2 | Reproducibilidad y Pipelines | `training.py` | `test_training.py`: 3 passed |
| 3 | Inyección de dependencias | Adaptadores y servicios | 3 archivos de tests: 20 passed |
| 4 | Calidad automática | Config de Ruff y pre-commit | Ruff y pre-commit sin errores |
| 5 | Testing y TDD | 6 tests propios | Tus tests escritos, algunos en rojo |
| 6 | Configuración y resiliencia | Config, logs, reintentos y cliente HTTP | `tests/unit`: 34 passed |
| 7 | APIs con FastAPI | Esquemas y `main.py` | Suite completa: 50 passed |
| 8 | Integración continua | CI en GitHub | CI en verde en `main` |

Cada sesión toma entre 2 y 2,5 horas. Si llevas 20 minutos atascado en un paso, mira solo ese archivo en `ai-service-modulo-1.zip` (la solución), ciérralo y escríbelo de memoria. También puedes pegarme el error o tu código.

## Antes de empezar

Necesitas tres herramientas y unos 30 minutos. Al final verás la mayoría de los tests fallando: ese es el punto de partida correcto.

### 1. Instala las herramientas

**uv** gestiona Python, los entornos y las dependencias. Instálalo con el comando de tu sistema:

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```bash
# macOS o Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Git** registra cada cambio. Después de instalarlo desde [git-scm.com](https://git-scm.com/), dile quién eres:

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu@correo.com"
```

**VS Code** con dos extensiones: Python (de Microsoft) y Ruff (de Astral). Cierra y abre la terminal, y comprueba con `uv --version` y `git --version`.

### 2. Abre el kit

Descomprime `ai-service-practica.zip` y, dentro de esa carpeta:

```bash
uv sync
git init
git add -A
git commit -m "chore: kit de práctica inicial"
code .
```

`uv sync` hace cuatro cosas: lee `pyproject.toml` y `uv.lock`, descarga Python 3.13 si no lo tienes, crea la carpeta `.venv/` e instala ahí las dependencias y tu propio paquete. En VS Code, elige el intérprete de `.venv` cuando te lo pida.

### 3. Corre los tests por primera vez

```bash
uv run pytest -m "not slow"
```

La última línea debe decir `27 failed, 6 passed, 1 deselected, 17 errors`. Qué significa cada parte:

| Resultado | Por qué |
| --- | --- |
| 27 failed | El test llegó a tu código y encontró un `NotImplementedError` |
| 17 errors | Falló la preparación del test (una fixture), por ejemplo entrenar el modelo de juguete |
| 6 passed | Tests que no dependen de tu código, como los de contrato |
| 1 deselected | El test lento que entrena con datos reales; `-m "not slow"` lo excluye |

Tu trabajo en las ocho sesiones es llevar esa línea a `50 passed`.

- [ ] uv y Git instalados y configurados
- [ ] Kit abierto en VS Code con el intérprete de `.venv`
- [ ] Primer commit hecho
- [ ] Primera corrida de tests con el resultado esperado

## Sesión 1 · Un proyecto, no un notebook

Al terminar entenderás por qué el código de producción vive en un paquete instalable, y habrás escrito las dos interfaces que sostienen todo el diseño. **Checkpoint:** ty sin errores en `domain/`.

### Concepto: de notebook a paquete

Un notebook guarda estado oculto: el resultado depende del orden en que corriste las celdas. Un **paquete** es una carpeta con `__init__.py` que se importa desde cualquier lugar con `import ai_service`, siempre con el mismo resultado.

`uv sync` instala tu paquete en **modo editable**: Python apunta a tu carpeta `src/`, así que cada cambio que guardas se ve sin reinstalar. El `src/` layout evita una trampa común: que un test importe un archivo suelto de la carpeta actual en vez del paquete instalado.

| En un notebook | En un paquete |
| --- | --- |
| Celdas que corres en cualquier orden | Funciones que se llaman con entradas explícitas |
| Variables globales compartidas | Datos que entran por parámetros y salen por `return` |
| Copias código entre notebooks | Importas `from ai_service.x import y` |
| Revisas el resultado a ojo | Un test lo verifica en cada cambio |

### Concepto: tipos y Protocols

Los **type hints** (`text: str`, `-> list[str]`) son documentación que una herramienta puede verificar. No cambian cómo corre Python, pero ty los lee y te avisa de errores antes de ejecutar nada.

Un **Protocol** describe qué métodos debe tener un objeto, sin obligarlo a heredar de nada. Piensa en un enchufe: cualquier aparato con la forma correcta encaja. Gracias a eso, `Summarizer` dependerá de "algo que sepa completar un prompt" y no de un proveedor concreto.

### Práctica A: inventario del notebook (Ejercicio 1)

Abre `notebooks/00_punto_de_partida.ipynb` (no hace falta correrlo). Tiene ocho comentarios `# PROBLEMA`. Crea `NOTAS.md` en la raíz del repo y completa esta tabla para los ocho (las celdas se cuentan solo entre las de código):

| Problema | Celda | Dónde vivirá en `src/` |
| Dependencia no declarada en ningún archivo | 1 | --- |
| Ruta del modelo escrita en el código | 2 | Variable `AI_MODEL_PATH` en `config.py` (Sesión 6) |
| Las metricas del modelo no se guardan | 5 | --- |
| API KEY escrita en el código | 2 | --- |
| Vectorizador y modelo se guardan por separado | 4 y 6 | Un `Pipeline` en `training.py` (Sesión 2) |
| Se llama a LLM sin timeout ni reintentos o manejo de errores  | 7 | --- |
| La ultima celda depende de ejecutar correctamente las anteriroes | 8 | --- |

### Ejemplo resuelto: `LLMClient`

Abre `src/ai_service/domain/ports.py` y reemplaza la clase `LLMClient` por esto:

```python
class LLMClient(Protocol):
    def complete(self, prompt: str, *, max_tokens: int = 512) -> str: ...
```

Línea por línea:

- `class LLMClient(Protocol)`: no es una clase que vayas a instanciar; es un contrato.
- `prompt: str`: el texto que se envía al modelo.
- `*`: todo lo que viene después se pasa por nombre. Obliga a escribir `complete(p, max_tokens=100)` y evita confundir el orden de argumentos.
- `-> str`: promete devolver texto.
- `...`: sin cuerpo. Un Protocol solo describe; las clases reales ponen la lógica.

### Tu turno: `Classifier`

En el mismo archivo, declara `Classifier` con un método `predict` que recibe una lista de textos y devuelve una lista de `Prediction`.

Pistas: tiene la misma forma que `LLMClient`; `Prediction` ya está importado. Cuando lo uses, borra el comentario `# noqa: F401` de ese import, porque ya no hace falta.

### Experimento: deja que ty te atrape

Crea `experimento.py` en la raíz con una clase que casi cumple el contrato:

```python
from ai_service.domain.ports import LLMClient


class ClienteMalo:
    def complete(self, prompt: int) -> str:
        return "hola"


cliente: LLMClient = ClienteMalo()
```

Corre `uv run ty check experimento.py`. Verás `invalid-assignment` con la explicación exacta: el parámetro `prompt` es `int` y el contrato pide `str`. Cambia `int` por `str`, vuelve a correrlo y el error desaparece. Ese error lo encontraste sin ejecutar nada. Borra el archivo al terminar.

### Checkpoint

```bash
uv run ty check src/ai_service/domain
```

Debe decir `All checks passed!`.

### Cierre

```bash
git add -A
git commit -m "feat: interfaces del dominio (LLMClient y Classifier)"
```

Para pensar:

1. ¿Qué pasaría con los tests si `Summarizer` importara directamente el SDK de un proveedor en vez de `LLMClient`?
2. ¿Por qué conviene que `max_tokens` se pase por nombre?

## Sesión 2 · Entornos reproducibles y el pipeline de entrenamiento

Al terminar sabrás qué garantiza un lockfile y habrás convertido el entrenamiento del notebook en tres funciones probadas. **Checkpoint:** `test_training.py` con 3 passed.

### Concepto: "en mi máquina funciona"

Un proyecto depende de librerías, y esas librerías dependen de otras. Las que tú pides son **dependencias directas**; las que llegan arrastradas son **transitivas**. Si cada máquina resuelve versiones distintas, el mismo código se comporta distinto.

- **Entorno virtual (`.venv/`):** una instalación de Python aislada por proyecto, para que dos proyectos no se pisen.
- **`pyproject.toml`:** lo que pides, con rangos (`scikit-learn>=1.5`).
- **`uv.lock`:** la versión exacta de cada paquete del árbol completo. Es lo que hace que tu laptop, el CI y Docker instalen lo mismo.
- **Versionado semántico (MAJOR.MINOR.PATCH):** un cambio de MAJOR puede romper tu código; las librerías en `0.x` pueden romperlo incluso en un MINOR.

### Práctica A: explora uv (Ejercicio 2)

1. Corre `uv tree --depth 1`. Verás tus dependencias directas con su versión fijada. Corre `uv tree` sin `--depth` y compara cuántos paquetes hay en total.
2. Agrega una librería y mira qué cambia:

```bash
uv add rich
git diff --stat
uv run python -c "import rich; rich.print('[bold green]Hola desde rich[/]')"
uv remove rich
git status
```

`uv add` modificó `pyproject.toml` y `uv.lock` a la vez. Después de `uv remove`, `git status` debería mostrar el repo limpio otra vez.

3. Borra la carpeta `.venv/` y corre `uv sync`. Mide cuánto tarda en reconstruir el entorno completo desde el lock.

### Concepto: Pipeline y semillas

En el notebook, el vectorizador y el modelo se guardan por separado. Si en producción transformas el texto de una forma distinta a la del entrenamiento, el modelo recibe datos que nunca vio. A eso se le llama **training-serving skew**.

Un `Pipeline` de scikit-learn encadena los pasos: `fit` entrena cada uno en orden y `predict` aplica las mismas transformaciones antes del modelo. Guardas un solo objeto y no hay forma de olvidar una pieza.

La **semilla** (`random_state`) hace que el entrenamiento dé el mismo resultado cada vez. Sin ella, un test que compara resultados fallaría al azar.

### Ejemplo resuelto: `build_pipeline`

En `src/ai_service/training.py`, reemplaza el cuerpo de `build_pipeline`:

```python
def build_pipeline(seed: int = 42) -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer(sublinear_tf=True)),
            ("clf", LogisticRegression(max_iter=1000, random_state=seed)),
        ]
    )
```

- Cada paso es una tupla `(nombre, objeto)`. El nombre permite inspeccionarlo después: `pipeline.named_steps["tfidf"]`.
- `sublinear_tf=True` suaviza el peso de las palabras muy repetidas en un mismo texto.
- `max_iter=1000` le da al optimizador suficientes iteraciones para converger.
- `random_state=seed` recibe la semilla desde afuera, para que el test pueda fijarla.

Borra los `# noqa: F401` de los imports que ya usas.

### Tu turno: `train_and_evaluate` y `save_artifacts`

`train_and_evaluate(dataset, seed)`:

1. Construye el pipeline con `build_pipeline(seed)`.
2. Entrénalo con `dataset.x_train` y `dataset.y_train`.
3. Predice sobre `dataset.x_test`.
4. Arma un diccionario con exactamente cuatro claves: `f1_macro`, `accuracy`, `n_train` y `n_test`. Para las métricas usa `round(float(...), 4)`.
5. Devuelve la tupla `(pipeline, metrics)`.

`save_artifacts(pipeline, metrics, out_dir, model_version)`:

1. Crea la carpeta con `out_dir.mkdir(parents=True, exist_ok=True)`.
2. Guarda el pipeline en `out_dir / "model.joblib"` con `joblib.dump`.
3. Escribe `metrics.json` con las métricas más la clave `model_version`. Pista: `{**metrics, "model_version": model_version}` une dos diccionarios.
4. Devuelve la ruta del modelo.

Pista: `float()` convierte el número de NumPy en un `float` de Python; así el JSON y los asserts quedan limpios.

### Checkpoint

```bash
uv run pytest tests/unit/test_training.py -v
```

Debe terminar en `3 passed`. Con `-v` ves el nombre de cada test: abre `tests/unit/test_training.py` y lee qué verifica cada uno. Uno de ellos entrena dos veces con la misma semilla y exige probabilidades idénticas.

### Si algo falla

| Mensaje | Causa probable |
| --- | --- |
| `NotImplementedError: TODO Sesión 2` | Quedó un `raise` sin reemplazar en esa función |
| `AssertionError` en `set(metrics)` | Las claves del diccionario no coinciden exactamente |
| `FileNotFoundError` al guardar | Falta crear la carpeta con `mkdir` |
| `ModuleNotFoundError: ai_service` | Corriste `pytest` sin `uv run`, fuera del entorno del proyecto |

### Cierre

```bash
git add -A
git commit -m "feat: pipeline de entrenamiento reproducible"
```

Para pensar:

1. ¿Qué falla concreta en producción evita guardar un `Pipeline` en vez del modelo solo?
2. Si agregas una librería que depende de otras cinco, ¿qué cambia en `pyproject.toml` y qué en `uv.lock`?

## Sesión 3 · Diseño en capas: inyección de dependencias

Al terminar sabrás separar "qué hace el sistema" de "con qué herramienta lo hace", y tendrás los servicios y adaptadores funcionando sin red. **Checkpoint:** 20 passed en tres archivos de tests.

### Concepto: quién crea las dependencias

Compara dos versiones del mismo servicio:

```python
# Acoplado: el servicio crea su propio cliente
class Summarizer:
    def summarize(self, text: str) -> str:
        client = ProveedorSDK(api_key="sk-...")
        return client.complete(text)


# Con inyección: alguien de afuera le entrega el cliente
class Summarizer:
    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm
```

La primera versión no se puede probar sin red ni dinero, y cambiar de proveedor obliga a editarla. En la segunda, el servicio solo conoce el Protocol `LLMClient`; quien lo construye decide si le entrega el proveedor real o uno falso. Eso es **inyección de dependencias**.

Un **fake** es una implementación real pero simple de una interfaz, pensada para tests: responde siempre lo mismo y anota lo que le pidieron.

### Ejemplo resuelto: `FakeLLMClient` y `Summarizer`

En `src/ai_service/adapters/llm.py`, reemplaza la clase `FakeLLMClient`:

```python
class FakeLLMClient:
    def __init__(self, reply: str = "ok", *, fail: bool = False) -> None:
        self.reply = reply
        self.fail = fail
        self.calls: list[str] = []

    def complete(self, prompt: str, *, max_tokens: int = 512) -> str:
        self.calls.append(prompt)
        if self.fail:
            raise LLMUnavailableError("Fallo simulado del proveedor")
        return self.reply
```

- `self.calls` guarda cada prompt recibido. Los tests lo leen para verificar qué se le envió al modelo.
- `fail=True` simula un proveedor caído, sin depender de que falle de verdad.
- Cumple `LLMClient` sin heredar de él: tiene el método con la firma correcta, y eso basta.

En `src/ai_service/services/summarizer.py`:

```python
class Summarizer:
    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    def summarize(self, text: str, max_words: int = 80) -> str:
        if not text.strip():
            raise ValueError("El texto está vacío")
        prompt = PROMPT.format(max_words=max_words, text=text)
        return self._llm.complete(prompt).strip()
```

- El guion bajo en `_llm` indica que es un detalle interno de la clase.
- La validación va antes de llamar al LLM: un texto vacío no debería costar tokens.
- `.strip()` limpia los espacios que los modelos suelen agregar al inicio o al final.

Verifica este primer bloque con `uv run pytest tests/unit/test_summarizer.py`: debe decir `7 passed`.

### Tu turno: el clasificador

1. **`TextClassifier`** en `services/classifier.py`. Guarda el clasificador en `__init__`. En `classify`: si no hay clasificador, `ModelNotLoadedError`; si la lista está vacía o algún texto queda vacío tras `strip()`, `ValueError`; si no, delega. Pista: `cleaned = [t.strip() for t in texts]` y `any(not t for t in cleaned)`.
2. **`SklearnClassifier.from_path`** en `adapters/classifier.py`. Es un constructor alternativo (`@classmethod`): carga el pipeline con `joblib.load(path)` y devuelve `cls(pipeline)`.
3. **`SklearnClassifier.predict`**. Esqueleto para completar:

```python
probas = self._pipeline.predict_proba(texts)  # una fila por texto, una columna por clase
classes = self._pipeline.classes_            # el nombre de cada columna
for row in probas:
    best = int(row.argmax())                 # índice de la clase más probable
    # TODO: arma un Prediction con classes[best] y row[best]
```

4. **`KeywordClassifier`**. En `__init__`, guarda las palabras en minúsculas y el `default`. En `predict`, para cada texto cuenta coincidencias por etiqueta con `texto.lower().count(palabra)`. Gana `max(hits, key=lambda k: hits[k])` y su score es sus coincidencias dividido entre el total. Sin coincidencias, `Prediction(label=default, score=0.0)`.
5. **`load_classifier`**. Si `Path(path).exists()`, devuelve `SklearnClassifier.from_path(path)`; si no, `None`.

### Experimento: cambia de adaptador sin tocar el servicio

Abre una consola con `uv run python` y prueba:

```python
from ai_service.adapters.classifier import KeywordClassifier
from ai_service.services.classifier import TextClassifier

servicio = TextClassifier(KeywordClassifier({"autos": ["car", "engine"], "salud": ["doctor"]}))
servicio.classify(["The doctor called", "My car engine failed"])
```

`TextClassifier` es el mismo que usará el modelo de scikit-learn. Ahora lee el test `test_el_servicio_funciona_con_cualquier_implementacion`: prueba exactamente esa idea.

### Checkpoint

```bash
uv run pytest tests/unit/test_training.py tests/unit/test_summarizer.py tests/unit/test_classifiers.py
```

Debe decir `20 passed`.

### Si algo falla

| Mensaje | Causa probable |
| --- | --- |
| `AttributeError: ... has no attribute '_classifier'` | No guardaste el parámetro en `__init__` |
| El test con `["ok", "   "]` no lanza `ValueError` | Validaste antes de hacer `strip()` |
| `score` distinto de 1.0 en el test de palabras clave | Dividiste entre el número de palabras, no entre el total de coincidencias |
| `AttributeError: 'numpy.str_' object has no attribute 'label'`  en el test de guardar y cargar | `from_path` devolvió el pipeline en vez de `cls(pipeline)` |

### Cierre

```bash
git add -A
git commit -m "feat: adaptadores y servicios con inyección de dependencias"
```

Para pensar:

1. Si mañana usas un modelo de Hugging Face en vez de scikit-learn, ¿qué archivos cambias y cuáles no?
2. ¿Por qué `FakeLLMClient` vive en `src/` y no dentro de `tests/`?

## Sesión 4 · Calidad automática: Ruff, ty y pre-commit

Al terminar, tu repo revisará solo el formato, los errores comunes y los tipos antes de cada commit. **Checkpoint:** `pre-commit run --all-files` con todo en `Passed`.

### Concepto: tres herramientas, tres preguntas

| Herramienta | Pregunta que responde | Ejemplo de lo que atrapa |
| --- | --- | --- |
| Formatter (`ruff format`) | ¿Se ve igual que el resto del código? | Comillas, espacios, saltos de línea |
| Linter (`ruff check`) | ¿Hay errores o malas prácticas? | Imports sin usar, `except` que traga errores, nombres confusos |
| Type checker (`ty`) | ¿Encajan los tipos? | Pasar un `int` donde se espera `str` |

Cuanto antes detectas un error, más barato es arreglarlo: en el editor cuesta segundos, en producción cuesta un incidente. A esa idea se le llama **shift-left**. **pre-commit** ejecuta estas herramientas automáticamente cada vez que haces `git commit`.

### Ejemplo resuelto: configurar Ruff

En `pyproject.toml`, reemplaza el comentario `TODO Sesión 4` por:

```toml
[tool.ruff]
line-length = 100
target-version = "py313"
extend-exclude = ["notebooks"] # el notebook de partida tiene problemas a propósito
force-exclude = true           # respeta la exclusión también en pre-commit

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "SIM", "N", "RUF", "PL"]
ignore = ["PLR0913"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["PLR2004"]
"scripts/**" = ["PLR2004"]
```

Cada letra de `select` activa una familia de reglas: E y F son errores básicos, I ordena imports, B detecta bugs comunes, UP moderniza la sintaxis, SIM simplifica, N revisa nombres, RUF son reglas propias de Ruff y PL viene de Pylint.

Ahora córrelo y lee la salida con calma:

1. `uv run ruff check .` lista cada problema con su código, archivo y línea.
2. Si un código no te dice nada, `uv run ruff rule RUF100` (con el código que veas) te explica la regla y por qué existe.
3. `uv run ruff check --fix .` corrige lo que es seguro corregir; el resto lo arreglas tú.
4. `uv run ruff format .` deja todo con el mismo formato.

Es probable que veas `RUF100` en los imports donde dejaste un `# noqa: F401` que ya no hace falta. Es Ruff avisándote que limpies.

### Tu turno: pre-commit

1. Crea `.pre-commit-config.yaml` en la raíz:

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.6
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: check-yaml
      - id: check-toml
      - id: end-of-file-fixer
      - id: trailing-whitespace
      - id: check-added-large-files # evita commitear modelos y datasets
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

2. Actívalo con `uv run pre-commit install`. Eso crea un script en `.git/hooks/` que Git ejecuta antes de cada commit.
3. Corre `uv run pre-commit run --all-files`. La primera vez descarga los hooks y puede corregir archivos; córrelo de nuevo hasta que todo diga `Passed`.
4. **Rompe algo a propósito.** Agrega `import os` al inicio de `services/summarizer.py` e intenta `git commit -am "prueba"`. El hook borra el import y el commit no se hace porque hubo cambios. Revisa el cambio, haz `git add -A` y vuelve a intentarlo.
5. **Ahora un error de tipos.** En `Summarizer.summarize`, cambia `-> str` por `-> int` e intenta hacer commit: el hook de ty lo bloquea. Deshaz el cambio.

### Checkpoint

```bash
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```

Los dos primeros sin errores y el tercero con todo en `Passed`. Corre también los tests de la Sesión 3: deben seguir en `20 passed`.

### Si algo falla

| Mensaje | Causa probable |
| --- | --- |
| `RUF100 Unused noqa directive` | Quedó un `# noqa` que ya no hace falta; `--fix` lo borra |
| `F401 ... imported but unused` | Un import que no usas: bórralo |
| `I001 Import block is un-sorted` | Orden de imports; `--fix` lo ordena |
| El hook `ty` dice que no encuentra `uv` | uv no está en el PATH que ve Git; abre una terminal nueva o reinstala uv |
| pre-commit modificó archivos y no hizo el commit | Es lo esperado: revisa el cambio, `git add -A` y vuelve a hacer commit |

### Cierre

```bash
git add -A
git commit -m "chore: Ruff, ty y pre-commit"
```

Para pensar:

1. ¿Por qué conviene que el formato lo decida una herramienta y no cada persona en un code review?
2. Piensa en un error que hayas tenido en un notebook: ¿cuál de estas tres herramientas lo habría detectado?

## Sesión 5 · Testing: AAA, fixtures, parametrize y TDD

Hasta ahora leíste tests ajenos; hoy escribes los tuyos, incluso para código que todavía no existe. **Checkpoint:** `tests/unit/test_propios.py` con al menos 6 tests, los pendientes marcados como `xfail`.

### Concepto: anatomía de un test

Casi todo test sigue el patrón **AAA**: *Arrange* (preparar), *Act* (ejecutar) y *Assert* (verificar). Este es uno del kit, anotado:

```python
def test_prompt_incluye_limite_de_palabras(llm: FakeLLMClient) -> None:
    # Arrange: la fixture `llm` ya preparó un FakeLLMClient
    summarizer = Summarizer(llm)
    # Act
    summarizer.summarize("texto", max_words=50)
    # Assert: miramos qué recibió el fake
    assert "50 palabras" in llm.calls[0]
```

| Herramienta de pytest | Para qué sirve | Dónde verla en el kit |
| --- | --- | --- |
| Fixture (`@pytest.fixture`) | Prepara algo que varios tests necesitan | `llm` en `test_summarizer.py` |
| `conftest.py` | Comparte fixtures entre archivos | `toy_dataset` y `toy_pipeline` |
| `@pytest.mark.parametrize` | Corre el mismo test con varias entradas | `test_texto_vacio_falla_sin_llamar_al_llm` |
| `pytest.raises` | Verifica que se lance una excepción | `test_text_classifier_sin_modelo_falla` |
| Marcadores (`@pytest.mark.slow`) | Agrupan tests para incluirlos o excluirlos | `tests/integration/test_modelo.py` |

**TDD** (test-driven development) invierte el orden: primero escribes el test y lo ves fallar (rojo), luego escribes el código mínimo para que pase (verde), y al final mejoras el código sin romper el test (refactor). Ver el test fallar primero importa: un test que nunca viste fallar puede no estar verificando nada.

La **cobertura** mide qué líneas se ejecutaron durante los tests. No mide si el resultado era correcto: un test sin `assert` también sube la cobertura.

### Ejemplo resuelto: tu primer test, en rojo

Crea `tests/unit/test_propios.py`. Este test verifica la función de reintentos que escribirás en la Sesión 6:

```python
import httpx
import pytest

from ai_service.adapters.retry import es_transitorio


def _error_http(status: int) -> httpx.HTTPStatusError:
    request = httpx.Request("POST", "https://llm.test/v1/complete")
    response = httpx.Response(status, request=request)
    return httpx.HTTPStatusError("error", request=request, response=response)


@pytest.mark.xfail(reason="es_transitorio se implementa en la Sesión 6", strict=True)
@pytest.mark.parametrize(
    ("status", "esperado"),
    [(429, True), (500, True), (503, True), (400, False), (401, False), (404, False)],
)
def test_es_transitorio_segun_status(status: int, esperado: bool) -> None:
    assert es_transitorio(_error_http(status)) is esperado
```

- `_error_http` es un helper: construye el error que lanzaría httpx ante ese código de respuesta.
- `parametrize` convierte una función en seis tests, uno por fila.
- `xfail(strict=True)` dice "espero que falle". Mantiene la suite en verde mientras tanto y, en cuanto la función funcione, pytest te obliga a quitar la marca.

Córrelo con `uv run pytest tests/unit/test_propios.py -v`. Verás seis `XFAIL`: rojo esperado.

### Tu turno: cinco tests más

Agrega al mismo archivo, uno por uno, y antes de correr cada uno predice si saldrá verde o rojo:

1. Un `httpx.ConnectTimeout("lento")` es transitorio. (Sesión 6: marca `xfail`.)
2. `KeywordClassifier` no distingue mayúsculas: `"CAR ENGINE"` da la misma etiqueta que en minúsculas. (Ya debería pasar.)
3. `KeywordClassifier` ante un empate: decide qué esperas y déjalo escrito en el test. Pista: `max` se queda con la primera etiqueta que encuentra.
4. `Summarizer` usa 80 palabras cuando no indicas `max_words`. Pista: mira `llm.calls[0]`.
5. `SummarizeRequest` rechaza `max_words=9` y acepta `max_words=10`. (Sesión 7: marca `xfail`.) Pista: `with pytest.raises(ValidationError): SummarizeRequest(text="hola", max_words=9)`.

Anota en `NOTAS.md` qué tests quedaron en `xfail` y en qué sesión deberían pasar.

### Experimento: ¿tus tests detectan errores?

Rompe el código a propósito: en `KeywordClassifier`, quita el `.lower()`. Corre tus tests: el número 2 debe fallar. Si no falla, el test no estaba verificando lo que creías. Restaura el código.

Luego mira la cobertura:

```bash
uv run pytest -m "not slow" --cov=ai_service --cov-report=term-missing
```

La columna `Missing` lista las líneas que ningún test ejecutó. Hoy verás muchas en `api/` y `config.py`: son las sesiones que faltan.

### Checkpoint

`uv run pytest tests/unit/test_propios.py -v` muestra al menos 6 tests, cada uno en `PASSED` o `XFAIL`, ninguno en `FAILED` o `ERROR`. Los 20 tests de las sesiones anteriores siguen en verde.

### Si algo falla

| Mensaje | Causa probable |
| --- | --- |
| `fixture 'llm' not found` | Esa fixture vive en otro archivo; defínela en el tuyo o muévela a `conftest.py` |
| `'xyz' not found in markers` | Usaste un marcador no registrado en `pyproject.toml` |
| `ImportError` en tu archivo | El test falla por la razón equivocada: revisa nombres y rutas de import |
| `XPASS(strict)` | El código ya funciona: quita la marca `xfail` de ese test |

### Cierre

```bash
git add -A
git commit -m "test: tests propios con xfail para lo pendiente"
```

Para pensar:

1. ¿Por qué 100 % de cobertura no garantiza que el código sea correcto?
2. ¿Qué aprendiste del empate en `KeywordClassifier` que no estaba escrito en ningún lado?

## Sesión 6 · Configuración, logs estructurados y reintentos

Al terminar, el servicio se configurará desde el entorno, registrará logs en JSON y tolerará fallas temporales del proveedor LLM. **Checkpoint:** `tests/unit` con 34 passed, más tus tests propios.

### Concepto: la configuración vive afuera del código

El mismo código corre en tu laptop, en CI y en producción; lo único que cambia es el entorno. Por eso rutas, proveedores y claves se leen de **variables de entorno** y se validan al arrancar: si falta algo, el servicio falla en el segundo 1, no a mitad de un request. Las claves nunca se escriben en el código ni se suben a Git.

### Concepto: logs que una máquina puede leer

Un `print("predicción lista en 42 ms")` lo entiende una persona. Una línea JSON como `{"event": "prediccion", "latencia_ms": 42, "request_id": "abc"}` también la entiende Cloud Logging: puedes filtrar todas las predicciones de más de 500 ms o seguir un request de punta a punta.

### Concepto: errores transitorios y backoff

Un 503 o un timeout suelen arreglarse solos en segundos; un 401 (clave inválida) no se arregla reintentando. Por eso solo se reintentan los **transitorios**. Entre intentos se espera cada vez más (**backoff exponencial**: \~1 s, \~2 s, \~4 s) y se suma un poco de azar (**jitter**) para que cien clientes no reintenten todos en el mismo milisegundo.

### Ejemplo resuelto: `Settings`

En `src/ai_service/config.py`, reemplaza el `TODO` por los campos:

```python
    env: Literal["local", "dev", "prod"] = "local"
    log_level: str = "INFO"
    llm_provider: Literal["fake", "http"] = "fake"
    llm_base_url: str = "https://api.example.com"
    llm_api_key: SecretStr = SecretStr("")
    llm_model: str = "modelo-x"
    llm_timeout_s: float = 30.0
    model_path: str = "artifacts/model.joblib"
    model_version: str = "v1"
```

- Con `env_prefix="AI_"`, el campo `llm_provider` se lee de la variable `AI_LLM_PROVIDER`.
- `Literal["fake", "http"]` acepta solo esos dos valores; cualquier otro falla al crear `Settings`.
- `SecretStr` oculta la clave al imprimir o loguear; para usarla hay que pedirla con `get_secret_value()`.

Compruébalo tú mismo con un valor inválido:

```bash
# macOS o Linux
AI_LLM_PROVIDER=otro uv run python -c "from ai_service.config import Settings; Settings()"
```

```powershell
# Windows (PowerShell)
$env:AI_LLM_PROVIDER="otro"; uv run python -c "from ai_service.config import Settings; Settings()"; Remove-Item Env:AI_LLM_PROVIDER
```

Verás un `ValidationError` que lista los valores permitidos.

### Ejemplo resuelto: reintentos con tenacity

En `src/ai_service/adapters/retry.py`, implementa `es_transitorio` y reemplaza el decorador provisional:

```python
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential_jitter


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

- `retry(...)` devuelve un **decorador**: una función que envuelve a otra y le agrega comportamiento, aquí volver a intentar.
- `stop_after_attempt(3)`: como máximo tres intentos en total.
- `reraise=True`: si los tres fallan, relanza el error original y no uno genérico de tenacity.

Borra los imports que ya no uses (`Callable`, `Any`); Ruff te los señalará.

### Tu turno

1. **`configure_logging`** en `logging_config.py`. El docstring lista los pasos; la pestaña Referencia (Bloque 6) muestra la forma de `structlog.configure`.
2. **`HttpLLMClient`** en `adapters/llm.py`, siguiendo su docstring. Pista para `complete`: un `try` que devuelve `self._post(prompt, max_tokens)` y un `except httpx.HTTPError as exc` que lanza `LLMUnavailableError(...) from exc`.
3. **`build_llm`**: un `if` sobre `settings.llm_provider`. Recuerda que el fake debe responder un texto que contenga `FakeLLMClient`.
4. Quita la marca `xfail` de tus tests de la Sesión 5 que ahora deberían pasar.

### Experimento: mira tus logs

```bash
uv run python -c "import structlog; from ai_service.logging_config import configure_logging; configure_logging(); structlog.get_logger().info('prediccion', modelo='v1', latencia_ms=42)"
```

Deberías ver una sola línea JSON con `event`, `modelo`, `latencia_ms`, `level` y `timestamp`.

Después abre `tests/unit/test_http_llm_client.py`: con `respx` simula un 503 seguido de un 200, tres 503 seguidos y un 401, sin tocar la red.

### Checkpoint

```bash
uv run pytest tests/unit -v
```

Debe mostrar los 34 tests del kit en `PASSED`, más los tuyos, sin `FAILED` ni `XPASS`.

### Si algo falla

| Mensaje | Causa probable |
| --- | --- |
| `AttributeError: 'function' object has no attribute 'retry'` | `con_reintentos` sigue siendo el decorador provisional |
| En el test de tres 503, `call_count` es 1 | `es_transitorio` no reconoce `HTTPStatusError` |
| En el test del 401, `call_count` es 3 | Incluiste un código 4xx entre los reintentables |
| `ValidationError` al crear `Settings` | Un valor de tu `.env` o de una variable no cumple el tipo |
| `XPASS(strict)` | Ese test ya pasa: quita su marca `xfail` |

### Cierre

```bash
git add -A
git commit -m "feat: configuración por entorno, logs JSON y reintentos"
```

Para pensar:

1. Si cien instancias reintentaran un 401 tres veces sin espera, ¿qué le pasaría al proveedor y a tu factura?
2. ¿Por qué es mejor que una configuración inválida falle al arrancar y no al primer request?

## Sesión 7 · La API con FastAPI

Al terminar tendrás una API documentada que valida lo que recibe, traduce los errores a códigos HTTP y carga el modelo una sola vez. **Checkpoint:** la suite completa con 50 passed.

### Concepto: una API es un contrato

Quien llama a tu servicio no ve tu código: solo ve qué puede enviar, qué recibe y qué código de respuesta obtiene. Ese contrato se escribe con modelos de Pydantic, y FastAPI los usa para validar cada request y generar la documentación en `/docs`.

| Código | Significa | En `ai-service` |
| --- | --- | --- |
| 200 | Todo salió bien | Resumen o clasificación generados |
| 422 | El request no cumple el contrato | Texto vacío, `max_words` fuera de rango |
| 503 | Una dependencia no está disponible | Proveedor LLM caído, modelo no entrenado |
| 500 | Un bug tuyo | Nunca debería pasar: si pasa, escribe un test que lo reproduzca |

### Concepto: qué se crea una vez y qué en cada request

Cargar un modelo puede tardar segundos. Si lo haces en cada request, la API es lenta; si lo haces al importar el módulo, los tests y las herramientas cargan el modelo aunque no lo necesiten. El **lifespan** es el lugar correcto: corre una vez al arrancar el servidor, y lo que va después del `yield` corre al apagarlo.

Las **dependencias** de FastAPI (`Depends`) son la misma inyección de la Sesión 3: FastAPI llama a una función en cada request y le pasa el resultado al endpoint. En los tests, `app.dependency_overrides` reemplaza esa función por una que devuelve fakes.

### Ejemplo resuelto: el endpoint de resumen

En `api/schemas.py`, completa tres modelos:

```python
Texto = Annotated[str, Field(min_length=1, max_length=20_000)]


class SummarizeRequest(BaseModel):
    text: Texto
    max_words: int = Field(default=80, ge=10, le=300)


class SummarizeResponse(BaseModel):
    summary: str
    model: str
    prompt_version: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
```

`Texto` es un tipo reutilizable: un string de 1 a 20 000 caracteres. El límite superior también protege tu presupuesto de tokens. `ge` y `le` significan "mayor o igual" y "menor o igual".

En `api/main.py`, reemplaza el bloque de imports por este (algunos los usarás recién en Tu turno; hasta entonces Ruff los marcará como no usados):

```python
import time
import uuid
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Annotated

import structlog
from fastapi import Depends, FastAPI, HTTPException, Request, Response

from ai_service import __version__
from ai_service.adapters.classifier import load_classifier
from ai_service.adapters.llm import build_llm
from ai_service.api.schemas import (
    ClassifyRequest,
    ClassifyResponse,
    HealthResponse,
    PredictionOut,
    SummarizeRequest,
    SummarizeResponse,
)
from ai_service.config import get_settings
from ai_service.domain.errors import LLMUnavailableError, ModelNotLoadedError
from ai_service.logging_config import configure_logging
from ai_service.services.classifier import TextClassifier
from ai_service.services.summarizer import PROMPT_VERSION, Summarizer

log = structlog.get_logger()
```

Y reemplaza el `lifespan`, `get_summarizer` y agrega dos endpoints:

```python
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    app.state.llm = build_llm(settings)
    app.state.classifier = load_classifier(settings.model_path)
    yield
    close = getattr(app.state.llm, "close", None)
    if callable(close):
        close()


def get_summarizer(request: Request) -> Summarizer:
    return Summarizer(request.app.state.llm)


@app.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    return HealthResponse(status="ok", model_loaded=request.app.state.classifier is not None)


@app.post("/v1/summaries", response_model=SummarizeResponse)
def summarize(
    body: SummarizeRequest,
    summarizer: Annotated[Summarizer, Depends(get_summarizer)],
) -> SummarizeResponse:
    try:
        summary = summarizer.summarize(body.text, max_words=body.max_words)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except LLMUnavailableError as exc:
        raise HTTPException(status_code=503, detail="Proveedor LLM no disponible") from exc
    return SummarizeResponse(
        summary=summary, model=get_settings().llm_model, prompt_version=PROMPT_VERSION
    )
```

- `app.state` es donde el lifespan deja lo que los requests van a usar.
- `body: SummarizeRequest`: FastAPI lee el JSON, lo valida y responde 422 solo si no cumple; tu código nunca ve un request inválido.
- `Annotated[Summarizer, Depends(get_summarizer)]`: en cada request, FastAPI llama a `get_summarizer` y te entrega el servicio.
- El endpoint traduce errores del **dominio** a HTTP. Nunca ve excepciones de httpx: eso lo resolvió el adaptador en la Sesión 6.

Levántalo con `uv run fastapi dev src/ai_service/api/main.py` y abre `http://127.0.0.1:8000/docs`. En `/v1/summaries` usa "Try it out": prueba un texto normal y luego uno vacío, y compara las respuestas.

### Tu turno: el endpoint de clasificación y el middleware

1. En `schemas.py`, completa `ClassifyRequest`, `PredictionOut` y `ClassifyResponse` según la tabla del docstring.
2. Escribe `get_text_classifier`, igual que `get_summarizer` pero con `app.state.classifier`.
3. Crea `POST /v1/classifications`: `ValueError` → 422 y `ModelNotLoadedError` → 503. Convierte cada `Prediction` en un `PredictionOut` y toma `model_version` de la configuración.
4. Agrega el middleware. Completa los `TODO` de este esqueleto:

```python
@app.middleware("http")
async def contexto_de_request(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    structlog.contextvars.clear_contextvars()
    request_id = ...  # TODO: header "x-request-id" o, si no viene, str(uuid.uuid4())
    structlog.contextvars.bind_contextvars(request_id=request_id)
    inicio = time.perf_counter()
    response = await call_next(request)
    # TODO: calcula latencia_ms, agrega el header x-request-id a la respuesta
    #       y registra un log "request" con método, ruta, status y latencia
    return response
```

5. Quita la marca `xfail` de tu test de `SummarizeRequest`.

### Experimento: el modelo real detrás de la API

1. Entrena con datos reales: `uv run python scripts/train.py` (descarga 20 Newsgroups la primera vez). Abre `artifacts/metrics.json`.
2. Reinicia el servidor. En `/docs`, `/health` debe mostrar `"model_loaded": true`.
3. Clasifica `"My car engine makes a strange noise"` y `"The patient needs a new treatment"`.
4. Mira la consola del servidor: cada request deja una línea JSON con su `request_id` y su latencia.

### Checkpoint

```bash
uv run pytest -m "not slow"
uv run ruff check .
uv run ty check src
```

Los tests deben terminar en `50 passed` más los tuyos, y Ruff y ty sin errores.

### Si algo falla

| Mensaje | Causa probable |
| --- | --- |
| `404 Not Found` en un test | El endpoint no existe o la ruta tiene un error de tipeo |
| `'State' object has no attribute 'llm'` | El lifespan no guardó el adaptador en `app.state` |
| 500 donde se esperaba 503 | No capturaste la excepción del dominio en el endpoint |
| 200 con un texto vacío | Al esquema le falta `min_length=1` |
| `KeyError: 'x-request-id'` | El middleware no agrega el header a la respuesta |

### Cierre

```bash
git add -A
git commit -m "feat: API de resumen y clasificación con FastAPI"
```

Para pensar:

1. ¿Qué pasaría con la latencia y la memoria si cargaras el modelo dentro del endpoint?
2. Si cambias de proveedor LLM, ¿cambia algo en `main.py`?

## Sesión 8 · Git, pull requests y CI en GitHub

Al terminar, tu repo vivirá en GitHub y ningún cambio entrará a `main` sin pasar formato, lint, tipos y tests en una máquina limpia. **Checkpoint:** CI en verde en `main` y un PR que el CI bloqueó a propósito.

### Concepto: `main` siempre funciona

En un equipo, `main` es la versión que se despliega, así que nunca se rompe. Cada cambio nace en una **rama** corta, se propone con un **pull request** (PR) y entra solo cuando pasa dos filtros: la revisión de una persona y el **CI**.

El CI (integración continua) es un robot que, en cada push, crea una máquina limpia, instala exactamente lo que dice `uv.lock` y corre tus verificaciones. Convierte "funciona en mi máquina" en "funciona en una máquina que nunca vio tu laptop". Una **regla de protección** sobre `main` impide hacer merge si el CI falla.

### Ejemplo resuelto: el workflow

Crea `.github/workflows/ci.yml`:

```yaml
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

- `on`: cuándo corre; aquí, en cada PR y en cada push a `main`.
- `runs-on: ubuntu-latest`: una máquina Linux nueva en cada ejecución, sin nada de tu laptop.
- `uses`: reutiliza una acción publicada (descargar el código, instalar uv). `run`: ejecuta un comando tuyo.
- `uv sync --locked`: falla si `uv.lock` no coincide con `pyproject.toml`; atrapa dependencias que olvidaste commitear.
- `--cov-fail-under=80`: el CI falla si la cobertura baja de 80 %.

Son los mismos comandos que ya corres en local; el CI solo garantiza que nadie se los salte.

### Tu turno

1. **Sube el repo.** En GitHub crea un repositorio privado vacío (sin README) llamado `ai-service`, y luego:

```bash
git add -A
git commit -m "ci: workflow de calidad"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/ai-service.git
git push -u origin main
```

2. **Mira el CI.** En la pestaña Actions del repo verás el workflow corriendo. Si sale en rojo, abre el paso que falló, lee el log, corrígelo en local y vuelve a hacer push.
3. **Protege `main`.** En la configuración del repo, crea una regla para `main` que exija pull request y que el check `quality` pase antes del merge. En un repo personal pide 0 aprobaciones: GitHub no te deja aprobar tu propio PR.
4. **Rompe el CI a propósito.**

```bash
git switch -c test/rompe-ci
# cambia el texto esperado en un assert de tests/unit/test_summarizer.py
git commit -am "test: rompe un test a propósito"
git push -u origin test/rompe-ci
```

Abre el PR en GitHub: el CI sale en rojo y el botón de merge queda bloqueado. Deshaz el cambio, haz push otra vez, espera el verde y usa "Squash and merge".

5. **Vuelve a `main`:** `git switch main`, `git pull` y borra la rama con `git branch -d test/rompe-ci`.
6. **Corre el test lento en local:** `uv run pytest -m slow` entrena con los datos reales y exige F1 macro ≥ 0,70.

### Checkpoint

- [ ] La pestaña Actions muestra el último run de `main` en verde
- [ ] `main` está protegida: no acepta push directo ni merge con CI en rojo
- [ ] Hay un PR cerrado que el CI bloqueó y otro que entró con squash merge
- [ ] `uv run pytest -m slow` pasa en tu máquina

### Si algo falla

| Mensaje | Causa probable |
| --- | --- |
| `uv sync --locked` falla en CI | Cambiaste dependencias y no commiteaste `uv.lock` |
| El workflow no aparece en Actions | El archivo no está en `.github/workflows/` o el YAML tiene mal la indentación |
| Pasa en local y falla en CI | El test depende de algo de tu laptop: un `.env`, un archivo en `artifacts/` o la red |
| `git push` rechaza tu contraseña | GitHub pide un token o SSH; lo más simple es `gh auth login` con GitHub CLI |
| No puedes hacer merge con CI en verde | La regla exige aprobaciones; bájalas a 0 en un repo personal |

### Cierre

El último commit de esta sesión ya entró por un PR. Para pensar:

1. ¿Qué garantiza el CI que tu laptop no puede garantizar?
2. ¿Qué paso del flujo te dio más fricción, y qué problema evita en un equipo de diez personas?

## Cierre del módulo

Con el CI en verde ya dominas lo fundamental del trabajo de un AI Engineer: código empaquetado, diseñado en capas, probado, configurable y verificado por una máquina en cada cambio.

### Checklist de dominio

Marca cada punto solo si puedes hacerlo sin mirar la guía:

- [ ] Crear un proyecto con `uv init --package`, agregar dependencias y explicar qué guarda `uv.lock`
- [ ] Explicar las cuatro capas de `ai-service` y en cuál va cada tipo de código
- [ ] Escribir un Protocol, un adaptador real y un fake para cualquier dependencia externa
- [ ] Configurar Ruff, ty y pre-commit desde cero
- [ ] Escribir tests con fixtures y parametrize, y usar `xfail` para lo pendiente
- [ ] Leer configuración del entorno con validación y secretos ocultos
- [ ] Distinguir errores transitorios de permanentes y reintentar solo los primeros
- [ ] Exponer un modelo con FastAPI con validación, códigos HTTP correctos y `/health`
- [ ] Dejar un CI que bloquea merges con tests rotos

### Compárate con la solución

Descomprime `ai-service-modulo-1.zip` junto a tu repo y corre `diff -ru ../ai-service/src src`. Anota en `NOTAS.md` tres diferencias y, para cada una, si tu versión es mejor, peor o solo distinta, y por qué. Después responde las preguntas de autoevaluación de la pestaña Referencia.

### Lo que sigue

En el Módulo 2 llevas el servicio a GCP: la configuración por entorno de la Sesión 6 es la que leerá Secret Manager. En el Módulo 3 este mismo repo se empaqueta en Docker sin cambiar una línea de `src/`.

Cuando termines una sesión, pégame tu diff o el link del PR y lo reviso con el checklist de code review del Bloque 8.
