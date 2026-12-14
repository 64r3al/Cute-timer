"""A normal, resizable share window for Discord streaming.

Unlike the OBS overlay, this window intentionally keeps its native Windows
title bar and border so Discord can identify it as a regular application
window in the share picker.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)

from .theme import DARK, LIGHT, stylesheet
from .widgets import CatMascot


class DiscordShareWindow(QMainWindow):
    """Standalone timer display with the exact share-window title requested."""

    closed = Signal()

    def __init__(self, dark: bool = False, parent=None) -> None:
        super().__init__(parent)
        self._dark = bool(dark)
        self.setWindowTitle("For Hannouna Lbennounaa")
        self.setMinimumSize(480, 380)
        self.resize(680, 500)
        self.setWindowIconText("For Hannouna Lbennounaa")

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(30, 24, 30, 24)
        root.setSpacing(18)

        header = QHBoxLayout()
        header.setSpacing(14)
        header.addWidget(CatMascot(size=76))
        brand_column = QVBoxLayout()
        brand_column.setSpacing(4)
        self.title_label = QLabel("FOR HANNOUNA LBENNOUNAA")
        self.title_label.setObjectName("shareTitle")
        self.subtitle_label = QLabel("A LITTLE FOCUS TIME, MADE WITH LOVE")
        self.subtitle_label.setObjectName("eyebrow")
        brand_column.addWidget(self.title_label)
        brand_column.addWidget(self.subtitle_label)
        header.addLayout(brand_column, 1)
        root.addLayout(header)

        self.share_card = QFrame()
        self.share_card.setObjectName("card")
        card_layout = QVBoxLayout(self.share_card)
        card_layout.setContentsMargins(24, 24, 24, 22)
        card_layout.setSpacing(14)

        status_row = QHBoxLayout()
        self.phase_label = QLabel("FOCUS TIME")
        self.phase_label.setObjectName("phasePill")
        self.session_label = QLabel("SESSION 01 / 04")
        self.session_label.setObjectName("muted")
        status_row.addWidget(self.phase_label)
        status_row.addStretch(1)
        status_row.addWidget(self.session_label)
        card_layout.addLayout(status_row)

        self.time_label = QLabel("25:00")
        self.time_label.setObjectName("shareTime")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(self.time_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(12)
        card_layout.addWidget(self.progress)

        self.task_label = QLabel("Your little mission: one thing at a time")
        self.task_label.setObjectName("shareTask")
        self.task_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.task_label.setWordWrap(True)
        card_layout.addWidget(self.task_label)
        root.addWidget(self.share_card, 1)

        footer_row = QHBoxLayout()
        footer_row.addStretch(1)
        self.footer_label = QLabel("CUTE TIMER  ·  STUDY CLUB")
        self.footer_label.setObjectName("eyebrow")
        footer_row.addWidget(self.footer_label)
        footer_row.addStretch(1)
        root.addLayout(footer_row)

        self.apply_theme(self._dark)
        self.update_snapshot({
            "phase": "focus",
            "remaining_seconds": 25 * 60,
            "total_seconds": 25 * 60,
            "progress": 0.0,
            "completed_sessions": 0,
            "session_in_cycle": 1,
            "cycle_length": 4,
        })

    def apply_theme(self, dark: bool) -> None:
        self._dark = bool(dark)
        palette = DARK if self._dark else LIGHT
        self.setStyleSheet(stylesheet(self._dark))
        self.title_label.setStyleSheet(
            f"font-size: 20px; font-weight: 900; letter-spacing: 0.7px; color: {palette['text']};"
        )
        self.time_label.setStyleSheet(
            f"font-size: 94px; font-weight: 900; letter-spacing: -4px; color: {palette['pink_dark']};"
        )
        self.task_label.setStyleSheet(
            f"font-size: 14px; font-weight: 650; color: {palette['text']};"
        )
        self.progress.setStyleSheet(
            f"QProgressBar {{ background: {palette['track']}; border: 0; border-radius: 6px; }}"
            f"QProgressBar::chunk {{ background: {palette['pink']}; border-radius: 6px; }}"
        )

    def update_snapshot(self, snapshot: dict) -> None:
        seconds = max(0, int(snapshot.get("remaining_seconds", 0)))
        self.time_label.setText(f"{seconds // 60:02d}:{seconds % 60:02d}")
        phase = snapshot.get("phase", "focus")
        self.phase_label.setText({
            "focus": "FOCUS TIME",
            "short_break": "SHORT BREAK",
            "long_break": "LONG BREAK",
        }.get(phase, "FOCUS TIME"))
        self.session_label.setText(
            f"SESSION {int(snapshot.get('session_in_cycle', 1)):02d} / {int(snapshot.get('cycle_length', 4)):02d}"
        )
        self.progress.setValue(round(float(snapshot.get("progress", 0.0)) * 100))

    def set_task(self, task: str) -> None:
        clean_task = (task or "").strip()
        self.task_label.setText(
            f"Today's mission: {clean_task}" if clean_task else "Your little mission: one thing at a time"
        )

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt API name
        self.closed.emit()
        super().closeEvent(event)
