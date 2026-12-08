"""Entrena el clasificador y guarda artifacts/model.joblib y artifacts/metrics.json.

Uso:
    uv run python scripts/train.py
    uv run python scripts/train.py --out artifacts --seed 42 --version v2

La primera ejecución descarga 20 Newsgroups (requiere internet).
"""

import argparse
from pathlib import Path

import structlog

from ai_service.logging_config import configure_logging
from ai_service.training import CATEGORIAS, load_newsgroups, save_artifacts, train_and_evaluate


def main() -> None:
    parser = argparse.ArgumentParser(description="Entrena el clasificador de ai-service")
    parser.add_argument("--out", type=Path, default=Path("artifacts"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--version", default="v1", help="versión del modelo para trazabilidad")
    args = parser.parse_args()

    configure_logging()
    log = structlog.get_logger()

    log.info("cargando_datos", categorias=list(CATEGORIAS))
    dataset = load_newsgroups(seed=args.seed)

    pipeline, metrics = train_and_evaluate(dataset, seed=args.seed)
    model_path = save_artifacts(pipeline, metrics, args.out, args.version)
    log.info("modelo_guardado", path=str(model_path), version=args.version, **metrics)


if __name__ == "__main__":
    main()
