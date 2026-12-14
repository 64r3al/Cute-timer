"""Accessible preferences dialog."""

from __future__ import annotations

from typing import Any

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QSpinBox,
    QVBoxLayout,
)


class SettingsDialog(QDialog):
    def __init__(self, settings: dict[str, Any], parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Your study preferences")
        self.setMinimumWidth(390)
        self.setModal(True)
        self._settings = settings.copy()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(14)
        title = QLabel("Make it yours")
        title.setStyleSheet("font-size: 21px; font-weight: 850;")
        subtitle = QLabel("A few little preferences for your study flow.")
        subtitle.setObjectName("muted")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        form = QFormLayout()
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(12)
        self.focus = self._spin(1, 180, settings["focus_minutes"])
        self.short_break = self._spin(1, 60, settings["short_break_minutes"])
        self.long_break = self._spin(1, 90, settings["long_break_minutes"])
        self.interval = self._spin(2, 4, settings["long_break_interval"])
        self.goal = self._spin(15, 1440, settings["daily_goal_minutes"], suffix=" min")
        form.addRow("Focus length", self.focus)
        form.addRow("Short break", self.short_break)
        form.addRow("Long break", self.long_break)
        form.addRow("Long break after", self.interval)
        form.addRow("Daily focus goal", self.goal)
        layout.addLayout(form)

        layout.addWidget(self._section("AUTOMATION"))
        self.auto_breaks = QCheckBox("Start breaks automatically")
        self.auto_breaks.setChecked(settings["auto_start_breaks"])
        self.auto_focus = QCheckBox("Start the next focus session automatically")
        self.auto_focus.setChecked(settings["auto_start_focus"])
        self.notifications = QCheckBox("Play a gentle notification at session changes")
        self.notifications.setChecked(settings["notifications"])
        for widget in (self.auto_breaks, self.auto_focus, self.notifications):
            layout.addWidget(widget)

        layout.addWidget(self._section("APPEARANCE"))
        appearance = QFormLayout()
        self.theme = QComboBox()
        self.theme.addItem("Soft pink · light", "light")
        self.theme.addItem("Midnight · dark", "dark")
        self.theme.setCurrentIndex(max(0, self.theme.findData(settings["theme"])))
        self.overlay_bg = QComboBox()
        self.overlay_bg.addItem("Soft glass", "glass")
        self.overlay_bg.addItem("Transparent", "transparent")
        self.overlay_bg.addItem("Chroma green", "chroma")
        self.overlay_bg.setCurrentIndex(max(0, self.overlay_bg.findData(settings["overlay_background"])))
        self.overlay_top = QCheckBox("Keep stream overlay on top")
        self.overlay_top.setChecked(settings["overlay_on_top"])
        appearance.addRow("App theme", self.theme)
        appearance.addRow("Overlay background", self.overlay_bg)
        appearance.addRow("Overlay", self.overlay_top)
        layout.addLayout(appearance)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Save)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        save_button = buttons.button(QDialogButtonBox.StandardButton.Save)
        if save_button:
            save_button.setObjectName("primaryButton")
        layout.addWidget(buttons)

    @staticmethod
    def _spin(minimum: int, maximum: int, value: int, suffix: str = " min") -> QSpinBox:
        spin = QSpinBox()
        spin.setRange(minimum, maximum)
        spin.setValue(int(value))
        spin.setSuffix(suffix)
        return spin

    @staticmethod
    def _section(text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("eyebrow")
        return label

    def values(self) -> dict[str, Any]:
        return {
            **self._settings,
            "focus_minutes": self.focus.value(),
            "short_break_minutes": self.short_break.value(),
            "long_break_minutes": self.long_break.value(),
            "long_break_interval": self.interval.value(),
            "daily_goal_minutes": self.goal.value(),
            "auto_start_breaks": self.auto_breaks.isChecked(),
            "auto_start_focus": self.auto_focus.isChecked(),
            "notifications": self.notifications.isChecked(),
            "theme": self.theme.currentData(),
            "overlay_background": self.overlay_bg.currentData(),
            "overlay_on_top": self.overlay_top.isChecked(),
        }
