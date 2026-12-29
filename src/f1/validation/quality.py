"""Separação de registros inválidos e duplicados."""

from dataclasses import dataclass

import pandas as pd

from f1.exceptions import DataValidationError
from f1.validation.contracts import DatasetContract


@dataclass(frozen=True, slots=True)
class QualityResult:
    """Registros separados entre válidos e rejeitados.

    ``duplicates`` conta as cópias idênticas removidas, que não são rejeições.
    """

    valid: pd.DataFrame
    rejected: pd.DataFrame
    duplicates: int

    @property
    def rejection_rate(self) -> float:
        """Proporção de registros rejeitados, entre 0 e 1."""
        total = len(self.valid) + len(self.rejected) + self.duplicates
        return len(self.rejected) / total if total else 0.0


def check_quality(
    raw: pd.DataFrame, normalized: pd.DataFrame, contract: DatasetContract
) -> QualityResult:
    """Separa registros inválidos e resolve chaves duplicadas.

    Args:
        raw: Dados brutos, com o mesmo índice de ``normalized``. Permitem
            distinguir uma ausência legítima de um valor que não foi convertido.
        normalized: Dados transformados.
        contract: Regras do conjunto.
    """
    is_invalid = _find_invalid(raw, normalized, contract)
    candidates = normalized[~is_invalid]
    distinct = candidates.drop_duplicates()
    # A origem não informa qual versão é a correta: nenhuma delas é aproveitada.
    is_conflicting = distinct.duplicated(subset=list(contract.key), keep=False)
    return QualityResult(
        valid=distinct[~is_conflicting].reset_index(drop=True),
        rejected=pd.concat([normalized[is_invalid], distinct[is_conflicting]]),
        duplicates=len(candidates) - len(distinct),
    )


def enforce_limits(
    result: QualityResult, contract: DatasetContract, max_rejection_rate: float
) -> None:
    """Interrompe quando a qualidade não permite a carga.

    Raises:
        DataValidationError: Se a taxa de rejeição ultrapassar o limite ou se
            não sobrar registro válido em um conjunto obrigatório.
    """
    if result.rejection_rate > max_rejection_rate:
        raise DataValidationError(
            f"Taxa de rejeição de {contract.name} ({result.rejection_rate:.1%}) "
            f"acima do limite ({max_rejection_rate:.1%})"
        )
    if result.valid.empty and not contract.allows_empty:
        raise DataValidationError(f"Nenhum registro válido em {contract.name}")


def _find_invalid(
    raw: pd.DataFrame, normalized: pd.DataFrame, contract: DatasetContract
) -> pd.Series:
    is_invalid = normalized[list(contract.key)].isna().any(axis="columns")
    for source, targets in contract.conversions.items():
        was_lost = normalized[list(targets)].isna().all(axis="columns")
        is_invalid |= raw[source].notna() & was_lost
    for column in contract.non_negative:
        is_invalid |= normalized[column].lt(0).fillna(value=False).astype(bool)
    return is_invalid
