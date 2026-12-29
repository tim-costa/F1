from f1.transformations.pit_stops import normalize_pit_stops


def test_normalize_pit_stops_uses_lane_duration(raw):
    result = normalize_pit_stops(raw["/pit"].assign(pit_duration=99.0))

    assert result["lane_duration_ms"].tolist() == [22500]
    assert result["stop_duration_ms"].isna().all()
    assert "pit_duration" not in result.columns


def test_normalize_pit_stops_accepts_empty_input(raw):
    result = normalize_pit_stops(raw["/pit"].iloc[:0].astype("object"))

    assert result.empty
    assert "lane_duration_ms" in result.columns
