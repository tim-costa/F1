from f1.transformations.stints import normalize_stints


def test_normalize_stints_uppercases_compound(raw):
    result = normalize_stints(raw["/stints"])

    assert result["compound"].tolist() == ["SOFT", "SOFT"]
    assert result["lap_end"].tolist() == [2, 2]
