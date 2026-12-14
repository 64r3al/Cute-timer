"""Cute Timer's light and midnight visual systems."""

LIGHT = {
    "window": "#FFF8FA",
    "surface": "#FFFFFF",
    "surface_alt": "#FFF0F4",
    "text": "#51434C",
    "muted": "#9C8791",
    "border": "#F3E3E9",
    "pink": "#E78EAE",
    "pink_dark": "#D96F98",
    "pink_soft": "#FBE1EA",
    "lavender": "#B9A8E8",
    "lavender_soft": "#EEE9FA",
    "mint": "#8FC8B4",
    "track": "#F5EAF0",
    "shadow": "rgba(112, 76, 94, 0.08)",
}

DARK = {
    "window": "#211C25",
    "surface": "#302834",
    "surface_alt": "#3A2D39",
    "text": "#FFF1F6",
    "muted": "#B9A8B2",
    "border": "#4B3948",
    "pink": "#EF9DBB",
    "pink_dark": "#F4B4CC",
    "pink_soft": "#563849",
    "lavender": "#C7B8F0",
    "lavender_soft": "#40384F",
    "mint": "#9CD6C2",
    "track": "#4B3948",
    "shadow": "rgba(0, 0, 0, 0.18)",
}


def stylesheet(dark: bool = False) -> str:
    c = DARK if dark else LIGHT
    return f"""
    QWidget {{
        color: {c['text']};
        font-family: 'Segoe UI', 'Inter', sans-serif;
        font-size: 13px;
    }}
    QMainWindow, QDialog {{ background: {c['window']}; }}
    QLabel {{ background: transparent; }}
    QFrame#card {{
        background: {c['surface']};
        border: 1px solid {c['border']};
        border-radius: 22px;
    }}
    QFrame#softCard {{
        background: {c['surface_alt']};
        border: 1px solid {c['border']};
        border-radius: 18px;
    }}
    QLabel#eyebrow {{ color: {c['muted']}; font-size: 10px; font-weight: 800; letter-spacing: 1.2px; }}
    QLabel#muted {{ color: {c['muted']}; }}
    QLabel#headline {{ color: {c['text']}; font-size: 23px; font-weight: 800; }}
    QLabel#statValue {{ color: {c['text']}; font-size: 22px; font-weight: 800; }}
    QLabel#phasePill {{
        color: {c['pink_dark']}; background: {c['pink_soft']};
        border: 1px solid {c['border']}; border-radius: 10px;
        padding: 7px 11px; font-size: 10px; font-weight: 800; letter-spacing: 0.9px;
    }}
    QPushButton {{
        background: {c['surface']}; color: {c['text']};
        border: 1px solid {c['border']}; border-radius: 13px;
        padding: 11px 16px; font-weight: 700;
    }}
    QPushButton:hover {{ background: {c['surface_alt']}; border-color: {c['pink']}; }}
    QPushButton:pressed {{ background: {c['pink_soft']}; }}
    QPushButton#primaryButton {{
        color: #FFFFFF; background: {c['pink']}; border: 0;
        border-radius: 15px; padding: 14px 24px; font-size: 14px; font-weight: 800;
    }}
    QPushButton#primaryButton:hover {{ background: {c['pink_dark']}; }}
    QPushButton#quietButton {{ background: transparent; border: 0; color: {c['muted']}; }}
    QPushButton#quietButton:hover {{ background: {c['surface_alt']}; color: {c['text']}; }}
    QLineEdit, QSpinBox, QComboBox {{
        color: {c['text']}; background: {c['surface']};
        border: 1px solid {c['border']}; border-radius: 11px;
        padding: 9px 11px; selection-background-color: {c['pink']};
    }}
    QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{ border-color: {c['pink']}; }}
    QComboBox::drop-down {{ border: 0; width: 24px; }}
    QProgressBar {{
        background: {c['track']}; border: 0; border-radius: 6px;
        height: 10px; text-align: center;
    }}
    QProgressBar::chunk {{ background: {c['pink']}; border-radius: 6px; }}
    QCheckBox {{ spacing: 9px; }}
    QCheckBox::indicator {{ width: 17px; height: 17px; border: 1px solid {c['border']}; border-radius: 5px; background: {c['surface']}; }}
    QCheckBox::indicator:checked {{ background: {c['pink']}; border-color: {c['pink']}; }}
    QDialogButtonBox QPushButton {{ min-width: 88px; }}
    QToolTip {{ color: {c['text']}; background: {c['surface']}; border: 1px solid {c['border']}; padding: 6px; }}
    """
