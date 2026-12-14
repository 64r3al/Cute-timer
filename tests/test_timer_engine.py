from app.timer_engine import TimerEngine


class FakeClock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now

    def advance(self, seconds: float):
        self.now += seconds


def make_engine(clock, **kwargs):
    return TimerEngine(
        focus_minutes=1,
        short_break_minutes=1,
        long_break_minutes=2,
        long_break_interval=4,
        clock=clock,
        **kwargs,
    )


def test_timer_counts_down_from_deadline_not_number_of_updates():
    clock = FakeClock()
    engine = make_engine(clock)
    engine.start()
    clock.advance(17.5)
    engine.update()
    assert engine.snapshot()["remaining_seconds"] == 43


def test_pause_and_resume_preserves_remaining_time():
    clock = FakeClock()
    engine = make_engine(clock)
    engine.start()
    clock.advance(20)
    engine.update()
    engine.pause()
    assert engine.snapshot()["remaining_seconds"] == 40
    clock.advance(50)
    engine.start()
    clock.advance(40)
    engine.update()
    assert engine.phase == "short_break"


def test_focus_completion_moves_to_short_break_and_counts_session():
    clock = FakeClock()
    engine = make_engine(clock)
    engine.start()
    clock.advance(60)
    engine.update()
    assert engine.phase == "short_break"
    assert engine.completed_sessions == 1
    assert engine.snapshot()["remaining_seconds"] == 60
    assert not engine.running


def test_fourth_completed_focus_session_selects_long_break():
    clock = FakeClock()
    engine = make_engine(clock)
    for expected in range(1, 5):
        engine.start()
        clock.advance(60)
        engine.update()
        assert engine.completed_sessions == expected
        if expected < 4:
            assert engine.phase == "short_break"
            engine.skip()
    assert engine.phase == "long_break"
    assert engine.snapshot()["remaining_seconds"] == 120


def test_skipping_focus_does_not_count_it_as_completed():
    clock = FakeClock()
    engine = make_engine(clock)
    engine.start()
    clock.advance(12)
    engine.skip()
    assert engine.phase == "short_break"
    assert engine.completed_sessions == 0


def test_automatic_break_and_focus_start_can_be_controlled_independently():
    clock = FakeClock()
    engine = make_engine(clock, auto_start_breaks=True, auto_start_focus=False)
    engine.start()
    clock.advance(60)
    engine.update()
    assert engine.phase == "short_break"
    assert engine.running
    clock.advance(60)
    engine.update()
    assert engine.phase == "focus"
    assert not engine.running


def test_focus_time_events_exclude_breaks_and_include_partial_sessions():
    clock = FakeClock()
    engine = make_engine(clock)
    collected = []
    engine.subscribe("focus_time_added", collected.append)
    engine.start()
    clock.advance(12.4)
    engine.update()
    engine.pause()
    engine.skip()
    engine.skip()
    clock.advance(30)
    engine.start()
    clock.advance(3.6)
    engine.update()
    assert sum(collected) == 16


def test_delayed_ui_wakeup_does_not_add_time_after_focus_deadline():
    clock = FakeClock()
    engine = make_engine(clock, auto_start_breaks=True)
    collected = []
    engine.subscribe("focus_time_added", collected.append)
    engine.start()
    clock.advance(75)
    engine.update()
    assert sum(collected) == 60
    assert engine.phase == "short_break"
    assert engine.running


def test_skip_at_the_exact_phase_boundary_does_not_skip_two_phases():
    clock = FakeClock()
    engine = make_engine(clock)
    engine.start()
    clock.advance(60)
    engine.skip()
    assert engine.phase == "short_break"
    assert engine.completed_sessions == 1
    assert not engine.running
