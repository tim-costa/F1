"""Fixtures compartilhadas, com dados sintéticos."""

from datetime import UTC, datetime

import pandas as pd
import pytest

SESSION_KEY = 100


class FakeSource:
    """Origem em memória que respeita o contrato de ``RaceSource``."""

    def __init__(self, payloads):
        self.payloads = payloads
        self.calls = []

    def fetch(self, endpoint, params):
        self.calls.append((endpoint, dict(params)))
        return self.payloads[endpoint]


@pytest.fixture
def now():
    return datetime(2024, 6, 1, tzinfo=UTC)


@pytest.fixture
def payloads():
    """Respostas da API para uma corrida com dois pilotos."""
    common = {"session_key": SESSION_KEY, "meeting_key": 10}
    return {
        "/sessions": [
            {
                **common,
                "session_name": "Race",
                "session_type": "Race",
                "year": 2024,
                "date_start": "2024-05-05T20:00:00+00:00",
                "date_end": "2024-05-05T22:00:00+00:00",
                "gmt_offset": "-04:00:00",
                "circuit_key": 1,
                "circuit_short_name": "Circuito",
                "country_name": "País",
                "location": "Cidade",
                "is_cancelled": False,
            }
        ],
        "/drivers": [
            {
                **common,
                "driver_number": number,
                "full_name": f" Piloto {number} ",
                "name_acronym": f"P{number}",
                "team_name": "Equipe",
                "team_colour": "FFFFFF",
            }
            for number in (1, 2)
        ],
        "/session_result": [
            {
                **common,
                "driver_number": number,
                "position": number,
                "number_of_laps": 2,
                "points": 25.0,
                "dnf": False,
                "dns": False,
                "dsq": False,
                "duration": 180.5,
                "gap_to_leader": gap,
            }
            for number, gap in ((1, 0), (2, "+1 LAP"))
        ],
        "/laps": [
            {
                **common,
                "driver_number": number,
                "lap_number": lap,
                "date_start": "2024-05-05T20:03:00.123000+00:00",
                "lap_duration": 90.123,
                "duration_sector_1": 30.0,
                "duration_sector_2": 30.0,
                "duration_sector_3": 30.123,
                "i1_speed": 280,
                "i2_speed": 270,
                "st_speed": None,
                "is_pit_out_lap": False,
            }
            for number in (1, 2)
            for lap in (1, 2)
        ],
        "/stints": [
            {
                **common,
                "driver_number": number,
                "stint_number": 1,
                "compound": "soft",
                "lap_start": 1,
                "lap_end": 2,
                "tyre_age_at_start": 0,
            }
            for number in (1, 2)
        ],
        "/pit": [
            {
                **common,
                "driver_number": 1,
                "lap_number": 1,
                "date": "2024-05-05T20:04:00+00:00",
                "lane_duration": 22.5,
                "stop_duration": None,
            }
        ],
    }


@pytest.fixture
def source(payloads):
    return FakeSource(payloads)


@pytest.fixture
def raw(payloads):
    """Dados brutos em formato tabular, por endpoint."""
    return {endpoint: pd.DataFrame.from_records(rows) for endpoint, rows in payloads.items()}
