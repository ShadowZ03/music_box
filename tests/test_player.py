import random

from musicbox.player import Player


class FakeBackend:
    def __init__(self):
        self.log = []
        self.is_busy = True
        self.volume = None
        self.bad = set()

    def play(self, path, start):
        if path in self.bad:
            raise RuntimeError("corrupt")
        self.log.append(("play", path, start))

    def pause(self):
        self.log.append(("pause",))

    def unpause(self):
        self.log.append(("unpause",))

    def stop(self):
        self.log.append(("stop",))

    def set_volume(self, v):
        self.volume = v

    def busy(self):
        return self.is_busy


class Clock:
    t = 100.0

    def __call__(self):
        return self.t


def make(**kw):
    clock = Clock()
    b = FakeBackend()
    p = Player(b, clock=clock, rng=random.Random(1), **kw)
    return p, b, clock


TRACKS = ["a", "b", "c", "d"]


def test_next_prev_and_repeat():
    p, b, clock = make()
    p.set_queue(TRACKS, 0, "Alb")
    assert p.current == "a"
    p.prev()  # at start, within 3s: wraps to last when repeating
    assert p.current == "d"
    p.next()
    assert p.current == "a"
    clock.t += 10
    p.prev()  # past 3s: restart same track
    assert p.current == "a" and b.log[-1] == ("play", "a", 0.0)


def test_no_repeat_stops_at_end():
    p, b, _ = make(repeat=False)
    p.set_queue(TRACKS, 3)
    p.next()
    assert p.status == p.STOPPED


def test_track_end_advances():
    p, b, clock = make()
    p.set_queue(TRACKS)
    b.is_busy = False
    p.tick()  # within grace period: ignored
    assert p.current == "a"
    clock.t += 1
    p.tick()
    assert p.current == "b"


def test_skips_bad_files():
    p, b, _ = make()
    b.bad = {"a", "b"}
    p.set_queue(TRACKS)
    assert p.current == "c" and p.status == p.PLAYING
    b.bad = set(TRACKS)
    p.set_queue(TRACKS)
    assert p.status == p.STOPPED


def test_shuffle_keeps_current_first_and_covers_all():
    p, _, _ = make()
    p.set_queue(TRACKS, 2)
    p.set_shuffle(True)
    assert p.current == "c"
    assert sorted(p.order) == [0, 1, 2, 3]
    p.set_shuffle(False)
    assert p.current == "c" and p.order == [0, 1, 2, 3]


def test_elapsed_excludes_pause():
    p, _, clock = make()
    p.set_queue(TRACKS)
    clock.t += 5
    p.pause()
    clock.t += 100
    assert p.elapsed == 5
    p.resume()
    clock.t += 2
    assert p.elapsed == 7


def test_volume_is_capped_and_clamped():
    p, b, _ = make(max_volume=0.5, volume_steps=10, volume_step=10)
    assert b.volume == 0.5
    p.volume_up()
    assert p.volume_step == 10
    for _ in range(20):
        p.volume_down()
    assert p.volume_step == 0 and b.volume == 0


def test_fade_in():
    p, b, clock = make(max_volume=1.0, volume_step=10)
    p.fade_in(10)
    assert b.volume < 0.1
    clock.t += 5
    p.tick()
    assert 0.4 < b.volume < 0.6
    clock.t += 6
    p.tick()
    assert b.volume == 1.0


def test_state_roundtrip_resumes_paused_without_sound(tmp_path):
    files = []
    for n in "xyz":
        f = tmp_path / f"{n}.mp3"
        f.write_bytes(b"")
        files.append(str(f))
    p, _, clock = make()
    p.set_queue(files, 1, "Alb")
    p.set_volume_step(3)
    clock.t += 42
    st = p.to_state()

    p2, b2, _ = make()
    p2.restore(st)
    assert p2.current == files[1] and p2.status == p2.PAUSED
    assert p2.elapsed == 42 and p2.volume_step == 3 and p2.album == "Alb"
    assert not any(e[0] == "play" for e in b2.log)  # nothing loaded yet
    p2.toggle()
    assert b2.log[-1] == ("play", files[1], 42.0)


def test_restore_ignores_missing_files():
    p, b, _ = make()
    p.restore({"queue": ["/nope.mp3"], "order": [0], "volume_step": 2})
    assert p.queue == [] and p.volume_step == 2


def test_jump_to_keeps_queue():
    p = Player(FakeBackend())
    p.set_queue(["a", "b", "c"], 0, "X")
    p.jump_to(2)
    assert p.current == "c" and p.queue == ["a", "b", "c"]
    p.next()
    assert p.current == "a"  # repeats
