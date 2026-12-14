"""Reusable hand-drawn widgets for Cute Timer."""

from __future__ import annotations

from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class CatMascot(QWidget):
    """Original tiny cat mascot drawn in Qt (no external copyrighted artwork)."""

    def __init__(self, parent: QWidget | None = None, size: int = 88) -> None:
        super().__init__(parent)
        self.setFixedSize(size, int(size * 0.84))
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt API name
        del event
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale = min(self.width() / 100, self.height() / 84)
        p.translate((self.width() - 100 * scale) / 2, (self.height() - 84 * scale) / 2)
        p.scale(scale, scale)
        ink = QColor("#68545E")
        fur = QColor("#FFFEFE")
        pink = QColor("#E98FB0")
        blush = QColor("#F7C6D5")
        p.setPen(QPen(ink, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(fur)
        p.drawPolygon(QPolygonF([QPointF(15, 29), QPointF(17, 5), QPointF(37, 18), QPointF(63, 18), QPointF(83, 5), QPointF(85, 29), QPointF(91, 43), QPointF(90, 61), QPointF(79, 73), QPointF(21, 73), QPointF(10, 61), QPointF(9, 43)]))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(blush)
        p.drawEllipse(QRectF(17, 47, 16, 8))
        p.drawEllipse(QRectF(67, 47, 16, 8))
        p.setPen(QPen(ink, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(36, 42, 36, 46)
        p.drawLine(64, 42, 64, 46)
        p.setPen(QPen(pink, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawPoint(50, 51)
        p.setPen(QPen(ink, 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawArc(QRectF(43, 51, 7, 6), 205 * 16, 130 * 16)
        p.drawArc(QRectF(50, 51, 7, 6), 205 * 16, 130 * 16)
        p.drawLine(26, 53, 9, 50)
        p.drawLine(27, 57, 11, 59)
        p.drawLine(74, 53, 91, 50)
        p.drawLine(73, 57, 89, 59)
        # Bow: a distinct, simple original accessory.
        p.setPen(QPen(QColor("#D87598"), 1.3))
        p.setBrush(pink)
        p.drawEllipse(QRectF(65, 10, 14, 12))
        p.drawEllipse(QRectF(81, 10, 14, 12))
        p.setBrush(QColor("#F5B7CB"))
        p.drawEllipse(QRectF(76, 13, 9, 9))
        p.end()


class ProgressRing(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(260, 260)
        self._progress = 0.0
        self._accent = "#E78EAE"
        self._track = "#F5EAF0"
        self.phase_label = QLabel("FOCUS SESSION")
        self.phase_label.setObjectName("eyebrow")
        self.time_label = QLabel("25:00")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setStyleSheet("font-size: 47px; font-weight: 850; letter-spacing: -2px;")
        self.hint_label = QLabel("one thing at a time")
        self.hint_label.setObjectName("muted")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 58, 30, 54)
        layout.setSpacing(4)
        layout.addWidget(self.phase_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.time_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.hint_label, alignment=Qt.AlignmentFlag.AlignCenter)

    def set_progress(self, progress: float) -> None:
        self._progress = max(0.0, min(1.0, float(progress)))
        self.update()

    def set_palette(self, accent: str, track: str) -> None:
        self._accent, self._track = accent, track
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt API name
        del event
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(14, 14, self.width() - 28, self.height() - 28)
        track_pen = QPen(QColor(self._track), 12, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        p.setPen(track_pen)
        p.drawArc(rect, 90 * 16, -360 * 16)
        if self._progress > 0:
            accent_pen = QPen(QColor(self._accent), 12, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            p.setPen(accent_pen)
            p.drawArc(rect, 90 * 16, int(-360 * self._progress * 16))
        # Tiny dot at the top gives the ring a finished, jewelry-like detail.
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(self._accent))
        p.drawEllipse(QRectF(self.width() / 2 - 4, 6, 8, 8))
        p.end()
