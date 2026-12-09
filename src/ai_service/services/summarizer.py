"""Caso de uso: resumir un texto con un LLM (Bloque 3).

TODO Sesión 3 · tests: tests/unit/test_summarizer.py
"""

from ai_service.domain.ports import LLMClient

PROMPT_VERSION = "resumen-v1"
PROMPT = "Resume el siguiente texto en máximo {max_words} palabras:\n\n{text}"


class Summarizer:
    """Recibe el ``LLMClient`` por constructor: nunca lo crea adentro."""

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    def summarize(self, text: str, max_words: int = 80) -> str:
        if not text.strip():
            raise ValueError("El texto está vacío")
        prompt = PROMPT.format(max_words=max_words, text=text)
        return self._llm.complete(prompt).strip()
