"""Esquema das tabelas no DuckDB."""

CREATE_TABLES = {
    "sessions": """
        CREATE TABLE IF NOT EXISTS sessions (
            session_key INTEGER PRIMARY KEY,
            meeting_key INTEGER,
            session_name VARCHAR,
            session_type VARCHAR,
            year INTEGER,
            date_start TIMESTAMPTZ,
            date_end TIMESTAMPTZ,
            gmt_offset VARCHAR,
            circuit_key INTEGER,
            circuit_short_name VARCHAR,
            country_name VARCHAR,
            location VARCHAR,
            is_cancelled BOOLEAN,
            run_id VARCHAR NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL
        )
    """,
    "drivers": """
        CREATE TABLE IF NOT EXISTS drivers (
            session_key INTEGER,
            driver_number INTEGER,
            full_name VARCHAR,
            name_acronym VARCHAR,
            team_name VARCHAR,
            team_colour VARCHAR,
            run_id VARCHAR NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL,
            PRIMARY KEY (session_key, driver_number)
        )
    """,
    "session_results": """
        CREATE TABLE IF NOT EXISTS session_results (
            session_key INTEGER,
            driver_number INTEGER,
            position INTEGER,
            number_of_laps INTEGER,
            points DOUBLE,
            dnf BOOLEAN,
            dns BOOLEAN,
            dsq BOOLEAN,
            duration_ms BIGINT,
            gap_to_leader_ms BIGINT,
            laps_behind INTEGER,
            run_id VARCHAR NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL,
            PRIMARY KEY (session_key, driver_number)
        )
    """,
    "laps": """
        CREATE TABLE IF NOT EXISTS laps (
            session_key INTEGER,
            driver_number INTEGER,
            lap_number INTEGER,
            date_start TIMESTAMPTZ,
            lap_duration_ms BIGINT,
            sector_1_ms BIGINT,
            sector_2_ms BIGINT,
            sector_3_ms BIGINT,
            i1_speed INTEGER,
            i2_speed INTEGER,
            st_speed INTEGER,
            is_pit_out_lap BOOLEAN,
            run_id VARCHAR NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL,
            PRIMARY KEY (session_key, driver_number, lap_number)
        )
    """,
    "stints": """
        CREATE TABLE IF NOT EXISTS stints (
            session_key INTEGER,
            driver_number INTEGER,
            stint_number INTEGER,
            compound VARCHAR,
            lap_start INTEGER,
            lap_end INTEGER,
            tyre_age_at_start INTEGER,
            run_id VARCHAR NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL,
            PRIMARY KEY (session_key, driver_number, stint_number)
        )
    """,
    "pit_stops": """
        CREATE TABLE IF NOT EXISTS pit_stops (
            session_key INTEGER,
            driver_number INTEGER,
            lap_number INTEGER,
            recorded_at TIMESTAMPTZ,
            lane_duration_ms BIGINT,
            stop_duration_ms BIGINT,
            run_id VARCHAR NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL,
            PRIMARY KEY (session_key, driver_number, lap_number)
        )
    """,
}

DELETE_SESSION = {
    "sessions": "DELETE FROM sessions WHERE session_key = ?",
    "drivers": "DELETE FROM drivers WHERE session_key = ?",
    "session_results": "DELETE FROM session_results WHERE session_key = ?",
    "laps": "DELETE FROM laps WHERE session_key = ?",
    "stints": "DELETE FROM stints WHERE session_key = ?",
    "pit_stops": "DELETE FROM pit_stops WHERE session_key = ?",
}

COUNT_SESSION = {
    "sessions": "SELECT count(*) FROM sessions WHERE session_key = ?",
    "drivers": "SELECT count(*) FROM drivers WHERE session_key = ?",
    "session_results": "SELECT count(*) FROM session_results WHERE session_key = ?",
    "laps": "SELECT count(*) FROM laps WHERE session_key = ?",
    "stints": "SELECT count(*) FROM stints WHERE session_key = ?",
    "pit_stops": "SELECT count(*) FROM pit_stops WHERE session_key = ?",
}
