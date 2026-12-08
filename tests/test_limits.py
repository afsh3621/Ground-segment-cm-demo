from pathlib import Path

import pytest

from tmcheck.cli import main
from tmcheck.limits import Limit, LimitDatabase, check_samples

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def db():
    return LimitDatabase.load(DATA / "limits.toml")


@pytest.mark.parametrize("value,expected", [
    (30.0, "NOMINAL"), (26.0, "NOMINAL"), (25.9, "WARNING"), (33.5, "WARNING"), (23.9, "ALARM"), (34.6, "ALARM"),
])
def test_classify_boundaries(value, expected):
    lim = Limit("BATT_V", "V", 26.0, 33.0, 24.0, 34.5)
    assert lim.classify(value) == expected


def test_inconsistent_limits_rejected():
    with pytest.raises(ValueError):
        Limit("X", "V", 10.0, 5.0, 0.0, 20.0)


def test_database_loads_with_version(db):
    assert db.version == "2.0"
    assert set(db.limits) == {"BATT_V", "BATT_T", "RW1_SPEED", "XBAND_PWR"}


def test_unknown_mnemonic_is_reported(db):
    events = check_samples(db, [{"time": "t0", "mnemonic": "NOPE", "value": "1"}])
    assert [e.status for e in events] == ["UNKNOWN"]


def test_sample_file_events(db, capsys):
    rc = main([str(DATA / "limits.toml"), str(DATA / "telemetry_sample.csv")])
    out = capsys.readouterr().out
    assert rc == 2                       # XBAND_PWR 5.4 W is below the hard limit
    assert "3 event(s)" in out           # BATT_V warning, BATT_T warning, XBAND_PWR alarm
