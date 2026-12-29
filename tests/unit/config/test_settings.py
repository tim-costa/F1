import logging

import pytest
from pydantic import ValidationError

from f1.config.logging_config import configure_logging
from f1.config.settings import Settings


def test_settings_reads_prefixed_variables(monkeypatch, tmp_path):
    monkeypatch.setenv("F1_DATABASE_PATH", str(tmp_path / "outro.duckdb"))
    monkeypatch.setenv("F1_REQUEST_INTERVAL_SECONDS", "0")

    settings = Settings(_env_file=None)

    assert settings.database_path == tmp_path / "outro.duckdb"
    assert settings.request_interval_seconds == 0


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("F1_MAX_REJECTION_RATE", "1.1"),
        ("F1_REQUEST_TIMEOUT_SECONDS", "0"),
        ("F1_REQUEST_INTERVAL_SECONDS", "-1"),
        ("F1_LOG_LEVEL", "VERBOSE"),
    ],
)
def test_settings_rejects_invalid_values(monkeypatch, name, value):
    monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_configure_logging_applies_level(monkeypatch):
    root = logging.RootLogger(logging.NOTSET)
    monkeypatch.setattr(logging, "root", root)

    configure_logging("ERROR")

    assert root.level == logging.ERROR
