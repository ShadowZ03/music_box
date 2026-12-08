from datetime import date, datetime

from musicbox import state
from musicbox.alarm import Alarm


def test_alarm_fires_once_in_window():
    a = Alarm(enabled=True, hour=7, minute=0)
    assert not a.due(datetime(2026, 1, 1, 6, 59))
    assert a.due(datetime(2026, 1, 1, 7, 3))
    a.mark_fired(date(2026, 1, 1))
    assert not a.due(datetime(2026, 1, 1, 7, 4))
    assert not a.due(datetime(2026, 1, 2, 7, 6))  # window passed (box was off)
    assert a.due(datetime(2026, 1, 2, 7, 0))


def test_alarm_disabled_and_adjust():
    a = Alarm(enabled=False, hour=23, minute=55)
    assert not a.due(datetime(2026, 1, 1, 23, 56))
    a.adjust(minutes=10)
    assert (a.hour, a.minute) == (0, 5)
    a.adjust(hours=-1)
    assert a.label() == "23:05"


def test_next_time():
    a = Alarm(hour=7)
    assert a.next_time(datetime(2026, 1, 1, 8)) == datetime(2026, 1, 2, 7)
    assert a.next_time(datetime(2026, 1, 1, 6)) == datetime(2026, 1, 1, 7)


def test_state_roundtrip(tmp_path):
    f = str(tmp_path / "sub" / "state.json")
    assert state.load(f) == {}
    state.save(f, {"a": 1})
    assert state.load(f) == {"a": 1}
    (tmp_path / "sub" / "state.json").write_text("{broken")
    assert state.load(f) == {}
    a = Alarm(enabled=True, hour=6, minute=30)
    assert Alarm.from_state(a.to_state()) == a


def test_config_load(tmp_path):
    import json
    import os

    from musicbox import config

    f = tmp_path / "c.json"
    f.write_text(json.dumps({"music_dirs": ["~/M"], "max_volume": 5, "bogus": 1}))
    cfg = config.load(f)
    assert cfg.music_dirs == [os.path.expanduser("~/M")]
    assert cfg.max_volume == 1.0
    assert config.load(tmp_path / "missing.json").max_volume == 0.7
