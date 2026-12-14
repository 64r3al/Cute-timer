"""Small, resilient JSON storage for preferences and today's study totals."""

from __future__ import annotations

import json
import os
import tempfile
import sys
from datetime import date
from pathlib import Path
from typing import Any

DEFAULT_SETTINGS: dict[str, Any] = {
    "focus_minutes": 25,
    "short_break_minutes": 5,
    "long_break_minutes": 15,
    "long_break_interval": 4,
    "daily_goal_minutes": 120,
    "auto_start_breaks": False,
    "auto_start_focus": False,
    "notifications": True,
    "theme": "light",
    "overlay_background": "glass",
    "overlay_on_top": True,
    "task_title": "",
}


def _data_dir() -> Path:
    if os.name == "nt" and os.environ.get("APPDATA"):
        base = Path(os.environ["APPDATA"])
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path.home() / ".config"
    folder = base / "CuteTimer"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _read_json(path: Path, fallback: dict[str, Any]) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else fallback.copy()
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return fallback.copy()


def _atomic_write(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(prefix=f".{path.stem}-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(temp_name, path)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def load_settings() -> dict[str, Any]:
    settings = DEFAULT_SETTINGS.copy()
    settings.update(_read_json(_data_dir() / "settings.json", {}))
    for key in ("focus_minutes", "short_break_minutes", "long_break_minutes"):
        try:
            settings[key] = max(1, min(180, int(settings[key])))
        except (TypeError, ValueError):
            settings[key] = DEFAULT_SETTINGS[key]
    for key in ("long_break_interval",):
        try:
            settings[key] = max(2, min(4, int(settings[key])))
        except (TypeError, ValueError):
            settings[key] = DEFAULT_SETTINGS[key]
    try:
        settings["daily_goal_minutes"] = max(15, min(1440, int(settings["daily_goal_minutes"])))
    except (TypeError, ValueError):
        settings["daily_goal_minutes"] = DEFAULT_SETTINGS["daily_goal_minutes"]
    if settings.get("theme") not in ("light", "dark"):
        settings["theme"] = "light"
    if settings.get("overlay_background") not in ("glass", "transparent", "chroma"):
        settings["overlay_background"] = "glass"
    settings["task_title"] = str(settings.get("task_title", ""))[:100]
    for key in ("auto_start_breaks", "auto_start_focus", "notifications", "overlay_on_top"):
        settings[key] = bool(settings.get(key, DEFAULT_SETTINGS[key]))
    return settings


def save_settings(settings: dict[str, Any]) -> None:
    clean = DEFAULT_SETTINGS.copy()
    clean.update(settings)
    _atomic_write(_data_dir() / "settings.json", clean)


def load_today_stats() -> dict[str, int | str]:
    today = date.today().isoformat()
    path = _data_dir() / "daily_stats.json"
    stored = _read_json(path, {})
    if stored.get("date") != today:
        return {"date": today, "focus_seconds": 0, "completed_sessions": 0}
    try:
        return {
            "date": today,
            "focus_seconds": max(0, int(stored.get("focus_seconds", 0))),
            "completed_sessions": max(0, int(stored.get("completed_sessions", 0))),
        }
    except (TypeError, ValueError):
        return {"date": today, "focus_seconds": 0, "completed_sessions": 0}


def save_today_stats(stats: dict[str, int | str]) -> None:
    payload = {
        "date": date.today().isoformat(),
        "focus_seconds": max(0, int(stats.get("focus_seconds", 0))),
        "completed_sessions": max(0, int(stats.get("completed_sessions", 0))),
    }
    _atomic_write(_data_dir() / "daily_stats.json", payload)
