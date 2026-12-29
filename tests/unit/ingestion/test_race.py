from f1.ingestion.race import ingest_race, ingest_season_sessions


def test_ingest_race_fetches_every_dataset_of_the_session(source):
    raw = ingest_race(source, 100)

    assert {name: len(rows) for name, rows in raw.items()} == {
        "sessions": 1,
        "drivers": 2,
        "session_results": 2,
        "laps": 4,
        "stints": 2,
        "pit_stops": 1,
    }
    assert all(params == {"session_key": 100} for _, params in source.calls)


def test_ingest_race_keeps_empty_dataset(source, payloads):
    payloads["/pit"] = []

    assert ingest_race(source, 100)["pit_stops"].empty


def test_ingest_season_filters_races(source):
    sessions = ingest_season_sessions(source, 2024)

    assert sessions["session_key"].tolist() == [100]
    assert source.calls == [("/sessions", {"year": 2024, "session_type": "Race"})]
