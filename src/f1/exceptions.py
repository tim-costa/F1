"""Exceções de domínio do projeto."""


class PipelineError(Exception):
    """Erro base dos pipelines."""


class IngestionError(PipelineError):
    """Falha ao obter dados da origem."""


class DataValidationError(PipelineError):
    """Dados fora do contrato esperado."""


class LoadError(PipelineError):
    """Falha ao ler ou gravar no destino."""
