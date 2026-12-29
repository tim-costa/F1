"""Ponto de entrada da linha de comando."""

import argparse
import logging
from collections.abc import Sequence
from datetime import UTC, datetime

from f1.config.logging_config import configure_logging
from f1.config.settings import get_settings
from f1.connectors.openf1_api import OpenF1Client
from f1.connectors.warehouse import RaceWarehouse
from f1.pipelines.race import run_race_pipeline, run_season_pipeline

logger = logging.getLogger(__name__)


def main(argv: Sequence[str] | None = None) -> int:
    """Executa o pipeline e devolve o código de saída do processo."""
    args = _parse_args(argv)
    settings = get_settings()
    configure_logging(settings.log_level)
    now = datetime.now(UTC)

    try:
        with (
            OpenF1Client(
                base_url=settings.api_base_url,
                timeout_seconds=settings.request_timeout_seconds,
                interval_seconds=settings.request_interval_seconds,
            ) as source,
            RaceWarehouse(settings.database_path) as sink,
        ):
            if args.year is None:
                run_race_pipeline(source, sink, args.session_key, now, settings.max_rejection_rate)
                return 0
            season = run_season_pipeline(source, sink, args.year, now, settings.max_rejection_rate)
            return 1 if season.failed else 0
    except Exception:
        logger.exception("Pipeline falhou session_key=%s year=%s", args.session_key, args.year)
        return 1


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="f1", description="Carga de corridas da API OpenF1")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--session-key", type=int, help="carrega uma corrida")
    target.add_argument("--year", type=int, help="carrega as corridas encerradas do ano")
    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(main())
