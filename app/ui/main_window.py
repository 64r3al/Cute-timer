"""Main Cute Timer desktop experience."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCloseEvent, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QGridLayout,
)

from app.storage import load_settings, save_settings, load_today_stats, save_today_stats
from app.timer_engine import TimerEngine
from .overlay_window import OverlayWindow
from .discord_share_window import DiscordShareWindow
from .settings_dialog import SettingsDialog
from .theme import LIGHT, DARK, stylesheet
from .widgets import CatMascot, ProgressRing


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings = load_settings()
        self.stats = load_today_stats()
        self._last_stats_save = 0
        self.engine = TimerEngine(
            focus_minutes=self.settings["focus_minutes"],
            short_break_minutes=self.settings["short_break_minutes"],
            long_break_minutes=self.settings["long_break_minutes"],
            long_break_interval=self.settings["long_break_interval"],
            auto_start_breaks=self.settings["auto_start_breaks"],
            auto_start_focus=self.settings["auto_start_focus"],
        )
        self.overlay = OverlayWindow(
            self.settings["overlay_background"], self.settings["overlay_on_top"], self
        )
        self.discord_window = DiscordShareWindow(self.settings.get("theme") == "dark", self)
        self.setWindowTitle("Cute Timer · Study Club")
        self.setMinimumSize(900, 680)
        self.resize(1180, 790)
        self._build_ui()
        self.overlay.finished.connect(lambda _result: self.overlay_button.setText("▣  Stream overlay"))
        self.discord_window.closed.connect(lambda: self.discord_button.setText("♡  Discord window"))
        self.discord_window.set_task(self.settings.get("task_title", ""))
        self._apply_theme()
        self._connect_engine()
        self._refresh(self.engine.snapshot())
        self._update_stats()

        self.ui_timer = QTimer(self)
        self.ui_timer.setInterval(200)
        self.ui_timer.timeout.connect(self.engine.update)
        self.ui_timer.start()
        QShortcut(QKeySequence("Space"), self, activated=self._toggle_timer)
        QShortcut(QKeySequence("Ctrl+R"), self, activated=self.engine.reset)

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(28, 22, 28, 18)
        root.setSpacing(18)

        header = QHBoxLayout()
        header.setSpacing(12)
        header.addWidget(CatMascot(size=55))
        brand_col = QVBoxLayout()
        brand_col.setSpacing(0)
        brand = QLabel("CUTE TIMER")
        brand.setStyleSheet("font-size: 18px; font-weight: 900; letter-spacing: 1.3px;")
        subbrand = QLabel("STUDY CLUB  ·  GENTLE FOCUS, ONE STEP AT A TIME")
        subbrand.setObjectName("eyebrow")
        brand_col.addWidget(brand)
        brand_col.addWidget(subbrand)
        header.addLayout(brand_col)
        header.addStretch(1)
        self.overlay_button = QPushButton("▣  Stream overlay")
        self.overlay_button.setToolTip("Open a separate, draggable timer window for OBS")
        self.overlay_button.clicked.connect(self._toggle_overlay)
        self.discord_button = QPushButton("♡  Discord window")
        self.discord_button.setToolTip("Open a normal, resizable window to share directly in Discord")
        self.discord_button.clicked.connect(self._toggle_discord_window)
        self.settings_button = QPushButton("⚙  Preferences")
        self.settings_button.clicked.connect(self._open_settings)
        header.addWidget(self.overlay_button)
        header.addWidget(self.discord_button)
        header.addWidget(self.settings_button)
        root.addLayout(header)

        content = QHBoxLayout()
        content.setSpacing(18)
        root.addLayout(content, 1)

        left = QFrame()
        left.setObjectName("card")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(28, 24, 28, 24)
        left_layout.setSpacing(14)
        top_line = QHBoxLayout()
        self.phase_pill = QLabel("FOCUS MODE")
        self.phase_pill.setObjectName("phasePill")
        self.session_label = QLabel("SESSION 01  /  04")
        self.session_label.setObjectName("muted")
        self.session_label.setStyleSheet("font-weight: 750; font-size: 11px;")
        top_line.addWidget(self.phase_pill)
        top_line.addStretch(1)
        top_line.addWidget(self.session_label)
        left_layout.addLayout(top_line)

        ring_row = QHBoxLayout()
        ring_row.addStretch(1)
        self.ring = ProgressRing()
        ring_row.addWidget(self.ring)
        ring_row.addStretch(1)
        left_layout.addLayout(ring_row, 1)

        controls = QHBoxLayout()
        controls.setSpacing(10)
        self.start_button = QPushButton("Start focus")
        self.start_button.setObjectName("primaryButton")
        self.start_button.setMinimumWidth(170)
        self.start_button.clicked.connect(self._toggle_timer)
        self.reset_button = QPushButton("↺  Reset")
        self.reset_button.clicked.connect(self.engine.reset)
        self.skip_button = QPushButton("Skip  →")
        self.skip_button.clicked.connect(self.engine.skip)
        controls.addStretch(1)
        controls.addWidget(self.reset_button)
        controls.addWidget(self.start_button)
        controls.addWidget(self.skip_button)
        controls.addStretch(1)
        left_layout.addLayout(controls)

        encouragement = QHBoxLayout()
        encouragement.addStretch(1)
        encouragement.addWidget(CatMascot(size=38))
        message = QLabel("Small steps still move you forward.")
        message.setObjectName("muted")
        message.setStyleSheet("font-size: 12px; font-style: italic;")
        encouragement.addWidget(message)
        encouragement.addStretch(1)
        left_layout.addLayout(encouragement)
        content.addWidget(left, 1.65)

        right_col = QVBoxLayout()
        right_col.setSpacing(14)
        content.addLayout(right_col, 1)

        task_card = self._card()
        task_layout = QVBoxLayout(task_card)
        task_layout.setContentsMargins(18, 16, 18, 16)
        task_layout.setSpacing(9)
        task_layout.addWidget(self._eyebrow("TODAY'S LITTLE MISSION"))
        self.task_input = QLineEdit(self.settings.get("task_title", ""))
        self.task_input.setPlaceholderText("What are we working on today?")
        self.task_input.setMaxLength(100)
        self.task_input.editingFinished.connect(self._save_task)
        task_layout.addWidget(self.task_input)
        right_col.addWidget(task_card)

        progress_card = self._card()
        progress_layout = QVBoxLayout(progress_card)
        progress_layout.setContentsMargins(18, 17, 18, 17)
        progress_layout.setSpacing(12)
        progress_layout.addWidget(self._eyebrow("YOUR DAILY PROGRESS"))
        progress_head = QHBoxLayout()
        self.focus_total_label = QLabel("0m")
        self.focus_total_label.setObjectName("statValue")
        self.goal_label = QLabel("of 2h goal")
        self.goal_label.setObjectName("muted")
        progress_head.addWidget(self.focus_total_label)
        progress_head.addStretch(1)
        progress_head.addWidget(self.goal_label)
        progress_layout.addLayout(progress_head)
        self.daily_bar = QProgressBar()
        self.daily_bar.setRange(0, 100)
        self.daily_bar.setValue(0)
        self.daily_bar.setTextVisible(False)
        progress_layout.addWidget(self.daily_bar)

        stats_grid = QGridLayout()
        stats_grid.setHorizontalSpacing(10)
        stats_grid.setVerticalSpacing(2)
        self.sessions_value = QLabel("0")
        self.sessions_value.setObjectName("statValue")
        self.sessions_caption = QLabel("sessions done")
        self.sessions_caption.setObjectName("muted")
        self.goal_percent = QLabel("0%")
        self.goal_percent.setObjectName("statValue")
        self.goal_caption = QLabel("daily goal")
        self.goal_caption.setObjectName("muted")
        stats_grid.addWidget(self.sessions_value, 0, 0)
        stats_grid.addWidget(self.goal_percent, 0, 1)
        stats_grid.addWidget(self.sessions_caption, 1, 0)
        stats_grid.addWidget(self.goal_caption, 1, 1)
        progress_layout.addLayout(stats_grid)
        right_col.addWidget(progress_card)

        routine_card = self._card()
        routine_layout = QVBoxLayout(routine_card)
        routine_layout.setContentsMargins(18, 17, 18, 17)
        routine_layout.setSpacing(11)
        routine_head = QHBoxLayout()
        routine_head.addWidget(self._eyebrow("YOUR STUDY RHYTHM"))
        routine_head.addStretch(1)
        self.preset_combo = QComboBox()
        self.preset_combo.addItem("Classic · 25 / 5", "classic")
        self.preset_combo.addItem("Deep work · 50 / 10", "deep")
        self.preset_combo.addItem("Long focus · 90 / 15", "long")
        self.preset_combo.addItem("Custom settings", "custom")
        current_preset = {
            (25, 5, 15): "classic",
            (50, 10, 20): "deep",
            (90, 15, 30): "long",
        }.get((self.settings["focus_minutes"], self.settings["short_break_minutes"], self.settings["long_break_minutes"]), "custom")
        self.preset_combo.setCurrentIndex(max(0, self.preset_combo.findData(current_preset)))
        self.preset_combo.currentIndexChanged.connect(self._apply_preset)
        routine_head.addWidget(self.preset_combo)
        routine_layout.addLayout(routine_head)
        dots = QHBoxLayout()
        dots.setSpacing(7)
        self.session_dots: list[QLabel] = []
        for index in range(self.engine.long_break_interval):
            dot = QLabel(str(index + 1))
            dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
            dot.setFixedSize(34, 34)
            dot.setStyleSheet("border-radius: 17px; font-weight: 800;")
            self.session_dots.append(dot)
            dots.addWidget(dot)
        dots.addStretch(1)
        routine_layout.addLayout(dots)
        self.rhythm_hint = QLabel("Focus gently. Your break is part of the plan.")
        self.rhythm_hint.setObjectName("muted")
        self.rhythm_hint.setWordWrap(True)
        routine_layout.addWidget(self.rhythm_hint)
        right_col.addWidget(routine_card)
        right_col.addStretch(1)

        footer = QHBoxLayout()
        footer_text = QLabel("MADE FOR SOFTER STUDY DAYS  ·  VERSION 1.0")
        footer_text.setObjectName("eyebrow")
        footer.addWidget(footer_text)
        footer.addStretch(1)
        shortcut = QLabel("SPACE  Start / pause     CTRL + R  Reset")
        shortcut.setObjectName("muted")
        shortcut.setStyleSheet("font-size: 10px;")
        footer.addWidget(shortcut)
        root.addLayout(footer)

    @staticmethod
    def _card() -> QFrame:
        frame = QFrame()
        frame.setObjectName("card")
        return frame

    @staticmethod
    def _eyebrow(text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("eyebrow")
        return label

    def _connect_engine(self) -> None:
        self.engine.subscribe("tick", self._refresh)
        self.engine.subscribe("state_changed", self._state_changed)
        self.engine.subscribe("phase_changed", self._phase_changed)
        self.engine.subscribe("focus_time_added", self._focus_time_added)
        self.engine.subscribe("focus_completed", self._focus_completed)
        self.engine.subscribe("timer_finished", self._timer_finished)

    def _apply_theme(self) -> None:
        dark = self.settings.get("theme") == "dark"
        palette = DARK if dark else LIGHT
        self.setStyleSheet(stylesheet(dark))
        self.discord_window.apply_theme(dark)
        self.ring.set_palette(palette["pink"], palette["track"])
        self._style_session_dots()

    def _style_session_dots(self) -> None:
        palette = DARK if self.settings.get("theme") == "dark" else LIGHT
        completed_in_cycle = self.engine.completed_sessions % self.engine.long_break_interval
        for index, dot in enumerate(self.session_dots):
            if index < completed_in_cycle:
                dot.setStyleSheet(f"background: {palette['pink']}; color: #FFFFFF; border-radius: 17px; font-weight: 850;")
            elif index == completed_in_cycle:
                dot.setStyleSheet(f"background: {palette['pink_soft']}; color: {palette['pink_dark']}; border: 1px solid {palette['pink']}; border-radius: 17px; font-weight: 850;")
            else:
                dot.setStyleSheet(f"background: {palette['surface_alt']}; color: {palette['muted']}; border: 1px solid {palette['border']}; border-radius: 17px; font-weight: 750;")

    def _refresh(self, snapshot: dict[str, Any]) -> None:
        seconds = snapshot["remaining_seconds"]
        self.ring.time_label.setText(f"{seconds // 60:02d}:{seconds % 60:02d}")
        self.ring.set_progress(snapshot["progress"])
        phase = snapshot["phase"]
        phase_names = {"focus": "FOCUS MODE", "short_break": "SHORT BREAK", "long_break": "LONG BREAK"}
        phase_captions = {"focus": "FOCUS SESSION", "short_break": "TAKE A BREATHER", "long_break": "LONG BREAK"}
        hints = {"focus": "one thing at a time", "short_break": "you've earned a pause", "long_break": "rest, reset, return"}
        self.phase_pill.setText(phase_names.get(phase, "FOCUS MODE"))
        self.ring.phase_label.setText(phase_captions.get(phase, "FOCUS SESSION"))
        self.ring.hint_label.setText(hints.get(phase, "one thing at a time"))
        self.session_label.setText(f"SESSION {snapshot['session_in_cycle']:02d}  /  {self.engine.long_break_interval:02d}")
        idle_label = "Resume" if seconds < snapshot["total_seconds"] else ("Start focus" if phase == "focus" else "Start break")
        self.start_button.setText("Pause" if snapshot["running"] else idle_label)
        self.start_button.setAccessibleName("Pause timer" if snapshot["running"] else "Start or resume timer")
        palette = DARK if self.settings.get("theme") == "dark" else LIGHT
        accent = palette["pink"] if phase == "focus" else (palette["lavender"] if phase == "short_break" else palette["mint"])
        self.ring.set_palette(accent, palette["track"])
        self.overlay.update_snapshot(snapshot)
        self.discord_window.update_snapshot(snapshot)
        self._style_session_dots()

    def _state_changed(self, running: bool) -> None:
        del running
        # _refresh is emitted immediately after the state event.

    def _phase_changed(self, phase: str) -> None:
        del phase
        if self.settings.get("notifications"):
            from PySide6.QtWidgets import QApplication
            QApplication.beep()
        self._refresh(self.engine.snapshot())

    def _focus_time_added(self, seconds: int) -> None:
        self.stats["focus_seconds"] = int(self.stats.get("focus_seconds", 0)) + seconds
        self._update_stats()
        self._last_stats_save += seconds
        if self._last_stats_save >= 10:
            save_today_stats(self.stats)
            self._last_stats_save = 0

    def _focus_completed(self, count: int) -> None:
        del count
        self.stats["completed_sessions"] = int(self.stats.get("completed_sessions", 0)) + 1
        save_today_stats(self.stats)
        self._update_stats()

    def _timer_finished(self, next_phase: str, completed: bool) -> None:
        del next_phase, completed
        self._refresh(self.engine.snapshot())

    def _update_stats(self) -> None:
        seconds = int(self.stats.get("focus_seconds", 0))
        minutes = seconds // 60
        total = f"{minutes // 60}h {minutes % 60:02d}m" if minutes >= 60 else f"{minutes}m"
        goal = int(self.settings["daily_goal_minutes"])
        percent = min(100, round(minutes / max(1, goal) * 100))
        self.focus_total_label.setText(total)
        self.goal_label.setText(f"of {goal // 60}h {goal % 60:02d}m goal" if goal >= 60 else f"of {goal}m goal")
        self.daily_bar.setValue(percent)
        self.sessions_value.setText(str(self.stats.get("completed_sessions", 0)))
        self.goal_percent.setText(f"{percent}%")

    def _toggle_timer(self) -> None:
        self.engine.toggle()
        self._refresh(self.engine.snapshot())

    def _toggle_overlay(self) -> None:
        if self.overlay.isVisible():
            self.overlay.hide()
            self.overlay_button.setText("▣  Stream overlay")
        else:
            self.overlay.update_snapshot(self.engine.snapshot())
            self.overlay.set_task(self.task_input.text())
            self.overlay.show()
            self.overlay.raise_()
            self.overlay_button.setText("▣  Hide overlay")

    def _toggle_discord_window(self) -> None:
        """Show or hide the normal window intended for Discord window sharing."""
        if self.discord_window.isVisible():
            self.discord_window.hide()
            self.discord_button.setText("♡  Discord window")
            return
        self.discord_window.set_task(self.task_input.text())
        self.discord_window.update_snapshot(self.engine.snapshot())
        self.discord_window.show()
        self.discord_window.raise_()
        self.discord_window.activateWindow()
        self.discord_button.setText("♡  Hide Discord window")

    def _open_settings(self) -> None:
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        self.settings = dialog.values()
        self.engine.set_durations(
            self.settings["focus_minutes"],
            self.settings["short_break_minutes"],
            self.settings["long_break_minutes"],
            self.settings["long_break_interval"],
        )
        self.engine.set_automation(self.settings["auto_start_breaks"], self.settings["auto_start_focus"])
        self.overlay.apply_background(self.settings["overlay_background"], self.settings["overlay_on_top"])
        save_settings(self.settings)
        self._apply_theme()
        self._update_stats()
        self._refresh(self.engine.snapshot())

    def _apply_preset(self, index: int) -> None:
        preset = self.preset_combo.itemData(index)
        presets = {
            "classic": (25, 5, 15),
            "deep": (50, 10, 20),
            "long": (90, 15, 30),
        }
        if preset == "custom":
            self._open_settings()
            return
        if preset not in presets:
            return
        focus, short_break, long_break = presets[preset]
        self.settings.update({
            "focus_minutes": focus,
            "short_break_minutes": short_break,
            "long_break_minutes": long_break,
        })
        self.engine.set_durations(focus, short_break, long_break, self.settings["long_break_interval"])
        save_settings(self.settings)
        self._refresh(self.engine.snapshot())

    def _save_task(self) -> None:
        self.settings["task_title"] = self.task_input.text().strip()[:100]
        save_settings(self.settings)
        self.overlay.set_task(self.settings["task_title"])
        self.discord_window.set_task(self.settings["task_title"])

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt API name
        self.engine.pause()
        self.settings["task_title"] = self.task_input.text().strip()[:100]
        save_settings(self.settings)
        save_today_stats(self.stats)
        self.overlay.close()
        self.discord_window.close()
        super().closeEvent(event)
