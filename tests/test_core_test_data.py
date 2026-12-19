from core_test_data import de441_fixture_path


def test_prefers_relocated_de441_fixture(tmp_path):
    legacy = tmp_path / "data/ephemerides/opm2/major-bodies/600y"
    legacy.mkdir(parents=True)
    assert de441_fixture_path(tmp_path) == legacy
    fixture = tmp_path / "tests/data/de441-600y"
    fixture.mkdir(parents=True)
    assert de441_fixture_path(tmp_path) == fixture
