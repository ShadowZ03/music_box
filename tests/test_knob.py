from musicbox.knob import VolumeKnob


class FakeEncoder:
    def __init__(self, a, b):
        self.pins = (a, b)
        self.when_rotated_clockwise = None
        self.when_rotated_counter_clockwise = None
        self.closed = False

    def close(self):
        self.closed = True


def test_clicks_are_collected_and_reset():
    enc = None

    def make(a, b):
        nonlocal enc
        enc = FakeEncoder(a, b)
        return enc

    knob = VolumeKnob(17, 27, make)
    assert enc.pins == (17, 27)
    enc.when_rotated_clockwise()
    enc.when_rotated_clockwise()
    enc.when_rotated_counter_clockwise()
    assert knob.take() == 1
    assert knob.take() == 0
    knob.close()
    assert enc.closed


def test_missing_hardware_is_harmless():
    def broken(a, b):
        raise RuntimeError("no GPIO")

    knob = VolumeKnob(17, 27, broken)
    assert knob.take() == 0
    knob.close()
