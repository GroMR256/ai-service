"""Errores propios del dominio (Bloque 6).

La API los traduce a códigos HTTP; los servicios nunca ven excepciones de httpx.
"""


class LLMUnavailableError(Exception):
    """El proveedor LLM no respondió después de los reintentos."""


class ModelNotLoadedError(Exception):
    """No hay un modelo de clasificación cargado (falta entrenar o el archivo no existe)."""
