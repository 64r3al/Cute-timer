"""Accurate, UI-independent Pomodoro timer engine.

The engine uses monotonic time and can be tested without Qt. The UI polls
``update`` from a short QTimer; elapsed time is always derived from a deadline,
not from the number of UI ticks received.
"""

from __future__ import annotations

import math
import time
from collections import defaultdict
from collections.abc import Callable
from typing import Any

PHASES = ("focus", "short_break", "long_break")


class TimerEngine:
    """A small event-driven Pomodoro state machine."""

    def __init__(
        self,
        focus_minutes: int = 25,
        short_break_minutes: int = 5,
        long_break_minutes: int = 15,
        long_break_interval: int = 4,
        auto_start_breaks: bool = False,
        auto_start_focus: bool = False,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._clock = clock
        self.durations = {
            "focus": self._valid_minutes(focus_minutes) * 60,
            "short_break": self._valid_minutes(short_break_minutes) * 60,
            "long_break": self._valid_minutes(long_break_minutes) * 60,
        }
        self.long_break_interval = max(2, min(4, int(long_break_interval)))
        self.auto_start_breaks = bool(auto_start_breaks)
        self.auto_start_focus = bool(auto_start_focus)

        self.phase = "focus"
        self.completed_sessions = 0
        self.total_seconds = self.durations[self.phase]
        self.remaining = float(self.total_seconds)
        self.running = False
        self._deadline: float | None = None
        self._last_update: float | None = None
        self._focus_fraction = 0.0
        self._listeners: dict[str, list[Callable[..., Any]]] = defaultdict(list)

    @staticmethod
    def _valid_minutes(value: int | float) -> int:
        return max(1, min(180, int(value)))

    def subscribe(self, event: str, callback: Callable[..., Any]) -> None:
        """Register a callback for an engine event."""
        self._listeners[event].append(callback)

    def _emit(self, event: str, *args: Any) -> None:
        for callback in tuple(self._listeners.get(event, ())):
            callback(*args)

    def snapshot(self) -> dict[str, Any]:
        remaining = max(0, math.ceil(self.remaining))
        return {
            "phase": self.phase,
            "remaining_seconds": remaining,
            "total_seconds": self.total_seconds,
            "progress": 1.0 - min(1.0, remaining / max(1, self.total_seconds)),
            "running": self.running,
            "completed_sessions": self.completed_sessions,
            "session_in_cycle": (self.completed_sessions % self.long_break_interval) + 1,
            "cycle_length": self.long_break_interval,
        }

    def _publish(self) -> None:
        self._emit("tick", self.snapshot())

    def start(self) -> None:
        if self.running:
            return
        now = self._clock()
        if self.remaining <= 0:
            self.remaining = float(self.total_seconds)
        self._deadline = now + self.remaining
        self._last_update = now
        self.running = True
        self._emit("state_changed", True)
        self._publish()

    def pause(self) -> None:
        if not self.running:
            return
        now = self._clock()
        self.update(now=now)
        # update() may have naturally completed the phase and stopped it.
        if not self.running:
            return
        assert self._deadline is not None
        self.remaining = max(0.0, self._deadline - now)
        self.running = False
        self._deadline = None
        self._last_update = None
        self._emit("state_changed", False)
        self._publish()

    def toggle(self) -> None:
        self.pause() if self.running else self.start()

    def reset(self) -> None:
        was_running = self.running
        self.running = False
        self._deadline = None
        self._last_update = None
        self.remaining = float(self.durations[self.phase])
        self.total_seconds = self.durations[self.phase]
        if was_running:
            self._emit("state_changed", False)
        self._publish()

    def skip(self) -> None:
        """Skip the current phase without counting an unfinished focus session."""
        now = self._clock()
        phase_before_update = self.phase
        if self.running:
            self.update(now=now)
            # If the deadline was already reached, update() has performed the
            # natural transition. Do not accidentally skip the new phase too.
            if self.phase != phase_before_update:
                return
        self._advance_phase(completed=False, now=now)
        self._publish()

    def set_durations(
        self,
        focus_minutes: int,
        short_break_minutes: int,
        long_break_minutes: int,
        long_break_interval: int | None = None,
    ) -> None:
        self.durations = {
            "focus": self._valid_minutes(focus_minutes) * 60,
            "short_break": self._valid_minutes(short_break_minutes) * 60,
            "long_break": self._valid_minutes(long_break_minutes) * 60,
        }
        if long_break_interval is not None:
            self.long_break_interval = max(2, min(4, int(long_break_interval)))
        self.total_seconds = self.durations[self.phase]
        self.remaining = float(self.total_seconds)
        self._deadline = None
        self._last_update = None
        was_running = self.running
        self.running = False
        if was_running:
            self._emit("state_changed", False)
        self._publish()

    def set_automation(self, auto_start_breaks: bool, auto_start_focus: bool) -> None:
        self.auto_start_breaks = bool(auto_start_breaks)
        self.auto_start_focus = bool(auto_start_focus)

    def update(self, now: float | None = None) -> None:
        """Refresh state from the monotonic clock; safe to call frequently."""
        if not self.running:
            return
        current = self._clock() if now is None else now
        if self._last_update is None:
            self._last_update = current
        previous_update = self._last_update
        elapsed = max(0.0, current - previous_update)
        self._last_update = current

        # A delayed UI wake-up must not count time beyond the focus deadline.
        active_elapsed = elapsed
        if self._deadline is not None:
            active_elapsed = min(active_elapsed, max(0.0, self._deadline - previous_update))
        if self.phase == "focus" and active_elapsed > 0:
            self._focus_fraction += active_elapsed
            whole_seconds = int(self._focus_fraction + 1e-9)
            if whole_seconds:
                self._focus_fraction -= whole_seconds
                self._emit("focus_time_added", whole_seconds)

        assert self._deadline is not None
        left = self._deadline - current
        if left <= 0:
            self.remaining = 0.0
            self._advance_phase(completed=True, now=current)
        else:
            self.remaining = left
        self._publish()

    def _advance_phase(self, completed: bool, now: float) -> None:
        old_running = self.running
        if self.phase == "focus":
            if completed:
                self.completed_sessions += 1
                self._emit("focus_completed", self.completed_sessions)
            if completed and self.completed_sessions % self.long_break_interval == 0:
                next_phase = "long_break"
            else:
                next_phase = "short_break"
        else:
            next_phase = "focus"

        self.phase = next_phase
        self.total_seconds = self.durations[next_phase]
        self.remaining = float(self.total_seconds)
        self._emit("phase_changed", next_phase)
        self._emit("timer_finished", next_phase, completed)

        should_auto_start = self.auto_start_focus if next_phase == "focus" else self.auto_start_breaks
        self.running = bool(should_auto_start)
        if self.running:
            self._deadline = now + self.remaining
            self._last_update = now
        else:
            self._deadline = None
            self._last_update = None
        if old_running != self.running:
            self._emit("state_changed", self.running)
