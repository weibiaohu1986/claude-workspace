import json
from pathlib import Path

DEFAULT_CONFIG = {
    "work_duration": 25,
    "short_break_duration": 5,
    "long_break_duration": 15,
    "long_break_after": 4,
    "auto_start_breaks": True,
    "auto_start_work": False,
    "sound_enabled": True,
    "notification_enabled": True,
    "always_on_top": False,
}

CONFIG_FILE = Path.home() / ".pomodoro" / "config.json"


def load_config() -> dict:
    if not CONFIG_FILE.exists():
        return DEFAULT_CONFIG.copy()
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = DEFAULT_CONFIG.copy()
        merged.update({k: v for k, v in data.items() if k in DEFAULT_CONFIG})
        return merged
    except Exception:
        return DEFAULT_CONFIG.copy()


def save_config(config: dict) -> None:
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = {k: config.get(k, DEFAULT_CONFIG[k]) for k in DEFAULT_CONFIG}
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
