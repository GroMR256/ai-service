"""Logging estructurado en JSON con structlog (Bloque 6)."""

import logging

import structlog


def configure_logging(level: str = "INFO") -> None:
    """Configura structlog para emitir una línea JSON por evento.

    TODO Sesión 6 · Bloque 6
    1. ``logging.basicConfig`` con el nivel recibido y formato ``"%(message)s"``.
    2. ``structlog.configure`` con estos procesadores, en orden: merge_contextvars,
       add_log_level, TimeStamper en ISO y JSONRenderer; y LoggerFactory de stdlib.
    Se verifica en la Sesión 7: la API lo llama al arrancar.
    """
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
    # raise NotImplementedError("TODO Sesión 6: configure_logging")
