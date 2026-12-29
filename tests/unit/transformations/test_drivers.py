from f1.transformations.drivers import normalize_drivers


def test_normalize_drivers_trims_text_and_drops_obsolete_columns(raw):
    result = normalize_drivers(raw["/drivers"].assign(country_code="BRA"))

    assert result["full_name"].tolist() == ["Piloto 1", "Piloto 2"]
    assert "country_code" not in result.columns
