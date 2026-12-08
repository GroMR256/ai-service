"""Test de calidad del modelo con datos reales (lento y con red: no corre en el CI rápido)."""

import pytest

from ai_service.training import load_newsgroups, train_and_evaluate

BASELINE_F1 = 0.70  # acordado antes de entrenar; documenta de dónde sale


@pytest.mark.slow
def test_modelo_supera_baseline() -> None:
    _, metrics = train_and_evaluate(load_newsgroups())
    assert metrics["f1_macro"] >= BASELINE_F1
