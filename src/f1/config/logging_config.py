"""Configuração de logging."""

import logging

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"


def configure_logging(level: str) -> None:
    """Configura o logging da aplicação. Deve ser chamada uma vez, no início."""
    logging.basicConfig(level=level, format=LOG_FORMAT)
