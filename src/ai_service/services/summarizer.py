"""Caso de uso: resumir un texto con un LLM (Bloque 3).

TODO Sesión 3 · tests: tests/unit/test_summarizer.py
"""

from ai_service.domain.ports import LLMClient

PROMPT_VERSION = "resumen-v1"
PROMPT = "Resume el siguiente texto en máximo {max_words} palabras:\n\n{text}"


class Summarizer:
    """Recibe el ``LLMClient`` por constructor: nunca lo crea adentro."""

    def __init__(self, llm: LLMClient) -> None:
        raise NotImplementedError("TODO Sesión 3: Summarizer.__init__")

    def summarize(self, text: str, max_words: int = 80) -> str:
        """TODO: ``ValueError`` si el texto está vacío o solo tiene espacios (sin llamar al
        LLM); si no, arma el prompt con ``PROMPT`` y devuelve la respuesta sin espacios
        al inicio ni al final.
        """
        raise NotImplementedError("TODO Sesión 3: Summarizer.summarize")
