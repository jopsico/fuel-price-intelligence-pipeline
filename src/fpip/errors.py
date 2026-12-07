"""Falhas de execução e diagnósticos recuperáveis."""

from enum import StrEnum


class FPIPError(Exception):
    """Erro conhecido do FPIP."""


class ConfigError(FPIPError):
    """Configuração inválida ou indisponível."""


class AcquisitionError(FPIPError):
    """Falha de aquisição."""


class IntegrityError(FPIPError):
    """Integridade de um artefato não confirmada."""


class SchemaError(FPIPError):
    """Contrato de dados incompatível."""


class ParseError(FPIPError):
    """Falha de parsing sem recuperação segura."""


class IntegrationError(FPIPError):
    """Falha fatal de integração."""


class PersistenceError(FPIPError):
    """Falha ao persistir um resultado ou evento."""


class PipelineError(FPIPError):
    """Falha fatal com identificação da etapa."""

    def __init__(self, stage: str) -> None:
        """Identifica a etapa sem copiar a mensagem da causa."""
        self.stage = stage
        super().__init__(f"Falha fatal na etapa {stage}.")


class ValidationIssue(StrEnum):
    """Códigos recuperáveis permitidos na trilha operacional."""

    INVALID_RECORD = "invalid_record"
    MISSING_FIELD = "missing_field"
