"""Settings manager for CyberSafe Challenges.

Persists user preferences such as:
- Sound effects enabled/disabled
- Background music enabled/disabled
- Hover TTS voiceover enabled/disabled (on by default)
- Global font scale / text size adjustment (1.0 = normal, 1.25 = large, etc.)
"""
import json
import os
import sys


def _default_settings_path() -> str:
    base = (
        os.path.dirname(os.path.abspath(sys.executable))
        if getattr(sys, 'frozen', False)
        else os.path.dirname(os.path.abspath(__file__))
    )
    if os.access(base, os.W_OK):
        return os.path.join(base, 'settings.json')
    appdata = os.environ.get('APPDATA') or os.path.expanduser('~')
    fallback = os.path.join(appdata, 'CyberSafeChallenges')
    os.makedirs(fallback, exist_ok=True)
    return os.path.join(fallback, 'settings.json')


SETTINGS_FILE = _default_settings_path()

DEFAULT_SETTINGS = {
    'music_enabled': True,
    'sfx_enabled': True,
    'voiceover_enabled': True,
    'font_scale': 1.0,  # Options: 0.85 (Small), 1.0 (Normal), 1.2 (Large), 1.35 (Extra Large)
    'music_volume': 0.6,
    'sfx_volume': 0.8,
}

_current_settings = dict(DEFAULT_SETTINGS)
_listeners = []


def load_settings() -> dict:
    global _current_settings
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                saved = json.load(f)
                _current_settings.update(saved)
        except Exception as e:
            print(f"Error loading settings: {e}")
    return _current_settings


def save_settings():
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(_current_settings, f, indent=2)
    except Exception as e:
        print(f"Error saving settings: {e}")


def get_setting(key: str, default=None):
    return _current_settings.get(key, default)


def set_setting(key: str, value):
    _current_settings[key] = value
    save_settings()
    for callback in _listeners:
        try:
            callback(key, value)
        except Exception as e:
            print(f"Error notifying setting listener: {e}")


def add_setting_listener(callback):
    if callback not in _listeners:
        _listeners.append(callback)


def toggle_music():
    new_val = not get_setting('music_enabled', True)
    set_setting('music_enabled', new_val)
    return new_val


def toggle_sfx():
    new_val = not get_setting('sfx_enabled', True)
    set_setting('sfx_enabled', new_val)
    return new_val


def toggle_voiceover():
    new_val = not get_setting('voiceover_enabled', True)
    set_setting('voiceover_enabled', new_val)
    return new_val


FONT_SCALES = [0.85, 1.0, 1.2, 1.35]

def cycle_font_scale():
    curr = get_setting('font_scale', 1.0)
    try:
        idx = FONT_SCALES.index(curr)
        next_idx = (idx + 1) % len(FONT_SCALES)
    except ValueError:
        next_idx = 1
    new_scale = FONT_SCALES[next_idx]
    set_setting('font_scale', new_scale)
    return new_scale


# Load on startup
load_settings()
