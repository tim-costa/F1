from f1.transformations.laps import normalize_laps


def test_normalize_laps_converts_times_and_keeps_missing_values(raw):
    rows = raw["/laps"]
    rows.loc[0, ["lap_duration", "duration_sector_1"]] = None

    result = normalize_laps(rows)

    assert result["lap_duration_ms"].isna().tolist() == [True, False, False, False]
    assert result["sector_1_ms"].isna().tolist() == [True, False, False, False]
    assert result["lap_duration_ms"].tolist()[1:] == [90123] * 3
    assert result["sector_3_ms"].tolist() == [30123] * 4
    assert result["st_speed"].isna().all()
