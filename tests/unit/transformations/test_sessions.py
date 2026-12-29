import pandas as pd

from f1.transformations.sessions import normalize_sessions


def test_normalize_sessions_converts_types(raw):
    session = normalize_sessions(raw["/sessions"]).iloc[0]

    assert session["session_key"] == 100
    assert session["date_end"] == pd.Timestamp("2024-05-05T22:00:00Z")
    assert session["gmt_offset"] == "-04:00:00"
    assert not session["is_cancelled"]
