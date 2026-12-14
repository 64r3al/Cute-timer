"""Compact, draggable overlay window designed for OBS window capture."""

from __future__ import annotations

from PySide6.QtCore import Qt, QPoint
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QPushButton

from .widgets import CatMascot


class OverlayWindow(QDialog):
    def __init__(self, background: str = "glass", always_on_top: bool = True, parent=None) -> None:
        super().__init__(parent)
        self._drag_offset: QPoint | None = None
        self._background = background
        self._always_on_top = always_on_top
        self._phase = "focus"
        self.setWindowTitle("Cute Timer · Stream Overlay")
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setMinimumSize(380, 150)
        self.resize(470, 176)

        self.shell = QFrame()
        self.shell.setObjectName("overlayShell")
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.addWidget(self.shell)
        shell_layout = QVBoxLayout(self.shell)
        shell_layout.setContentsMargins(18, 12, 18, 15)
        shell_layout.setSpacing(6)

        top = QHBoxLayout()
        brand = QLabel("CUTE TIMER  /  STUDY CLUB")
        brand.setStyleSheet("font-size: 10px; font-weight: 850; letter-spacing: 1.2px;")
        top.addWidget(brand)
        top.addStretch(1)
        self.pin_label = QLabel("ON TOP")
        self.pin_label.setStyleSheet("font-size: 9px; font-weight: 800; color: #B66E8B;")
        close = QPushButton("×")
        close.setFixedSize(25, 25)
        close.setStyleSheet("QPushButton { border: 0; background: transparent; font-size: 19px; padding: 0; }")
        close.clicked.connect(self.close)
        top.addWidget(self.pin_label)
        top.addWidget(close)
        shell_layout.addLayout(top)

        content = QHBoxLayout()
        content.setSpacing(14)
        content.addWidget(CatMascot(size=78))
        text_col = QVBoxLayout()
        text_col.setSpacing(0)
        self.phase_label = QLabel("FOCUS TIME")
        self.phase_label.setStyleSheet("font-size: 11px; font-weight: 850; letter-spacing: 1.1px;")
        self.time_label = QLabel("25:00")
        self.time_label.setStyleSheet("font-size: 48px; font-weight: 900; letter-spacing: -2px;")
        self.task_label = QLabel("one thing at a time")
        self.task_label.setStyleSheet("font-size: 11px; color: #927D87;")
        text_col.addWidget(self.phase_label)
        text_col.addWidget(self.time_label)
        text_col.addWidget(self.task_label)
        content.addLayout(text_col, 1)
        shell_layout.addLayout(content)

        self.apply_background(background, always_on_top)
        self.update_snapshot({"phase": "focus", "remaining_seconds": 1500, "completed_sessions": 0, "session_in_cycle": 1})

    def apply_background(self, background: str, always_on_top: bool) -> None:
        self._background = background
        self._always_on_top = always_on_top
        if background == "chroma":
            self.setStyleSheet("QDialog { background: #00FF00; }")
            self.shell.setStyleSheet("QFrame#overlayShell { background: rgba(255, 250, 252, 245); border: 2px solid #FFFFFF; border-radius: 19px; }")
        elif background == "transparent":
            self.setStyleSheet("QDialog { background: transparent; }")
            self.shell.setStyleSheet("QFrame#overlayShell { background: rgba(37, 29, 39, 205); color: #FFF7FA; border: 1px solid rgba(255,255,255,70); border-radius: 19px; }")
            self._set_text_color("#FFF7FA")
            self.task_label.setStyleSheet("font-size: 11px; color: #EADDE4;")
        else:
            self.setStyleSheet("QDialog { background: transparent; }")
            self.shell.setStyleSheet("QFrame#overlayShell { background: rgba(255, 248, 250, 238); border: 1px solid #F0DCE5; border-radius: 19px; }")
            self._set_text_color("#51434C")
        if background != "transparent":
            self._set_text_color("#51434C")
            self.task_label.setStyleSheet("font-size: 11px; color: #927D87;")
        was_visible = self.isVisible()
        flags = Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint
        if always_on_top:
            flags |= Qt.WindowType.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        if was_visible:
            self.show()

    def _set_text_color(self, color: str) -> None:
        for label in (self.phase_label, self.time_label):
            label.setStyleSheet(f"color: {color}; font-weight: 900;" + (" font-size: 48px; letter-spacing: -2px;" if label is self.time_label else " font-size: 11px; letter-spacing: 1.1px;"))

    def update_snapshot(self, snapshot: dict) -> None:
        seconds = max(0, int(snapshot.get("remaining_seconds", 0)))
        self.time_label.setText(f"{seconds // 60:02d}:{seconds % 60:02d}")
        phase = snapshot.get("phase", "focus")
        self._phase = phase
        self.phase_label.setText({"focus": "FOCUS TIME", "short_break": "LITTLE BREAK", "long_break": "LONG BREAK"}.get(phase, "FOCUS TIME"))

    def set_task(self, task: str) -> None:
        self.task_label.setText(task.strip() or "one thing at a time")

    def mousePressEvent(self, event) -> None:  # noqa: N802 - Qt API name
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802 - Qt API name
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 - Qt API name
        self._drag_offset = None
        super().mouseReleaseEvent(event)
