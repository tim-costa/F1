"""Conversões de tipo compartilhadas pelas transformações.

Valores que não podem ser convertidos viram nulos, para que a etapa de validação
os rejeite de forma explícita.
"""

import pandas as pd

MILLISECONDS_PER_SECOND = 1_000


def to_integer(values: pd.Series) -> pd.Series:
    """Converte para inteiro. Números com parte fracionária viram nulos."""
    numbers = to_number(values)
    return numbers.where(numbers % 1 == 0).astype("Int64")


def to_number(values: pd.Series) -> pd.Series:
    """Converte para número real. Infinitos viram nulos."""
    numbers = pd.to_numeric(values, errors="coerce").astype("float64")
    return numbers.where(numbers.abs() != float("inf"))


def to_milliseconds(seconds: pd.Series) -> pd.Series:
    """Converte segundos em milissegundos inteiros."""
    return (to_number(seconds) * MILLISECONDS_PER_SECOND).round().astype("Int64")


def to_boolean(values: pd.Series) -> pd.Series:
    """Converte para booleano, aceitando somente ``True`` e ``False``."""
    flags = [value if isinstance(value, bool) else None for value in values]
    return pd.Series(flags, index=values.index, dtype="boolean")


def to_utc_timestamp(values: pd.Series) -> pd.Series:
    """Converte textos ISO 8601 em instantes UTC."""
    return pd.to_datetime(values, errors="coerce", utc=True, format="ISO8601")


def to_text(values: pd.Series) -> pd.Series:
    """Remove espaços das pontas. Textos em branco viram nulos."""
    text = values.astype("string").str.strip()
    return text.mask(text == "")
