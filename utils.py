from kivy.graphics import Color, Rectangle, Line
import os
import sys
import toml

from default_content import DEFAULT_TOML_CONTENT


def app_dir() -> str:
    """Directory holding the executable (when frozen) or source files."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def bundle_dir() -> str:
    """Directory holding bundled assets (PyInstaller _MEIPASS when frozen)."""
    if getattr(sys, 'frozen', False):
        return getattr(sys, '_MEIPASS', app_dir())
    return app_dir()


def resource_path(*parts: str) -> str:
    """Resolves a resource path, preferring external files beside the executable."""
    external = os.path.join(app_dir(), *parts)
    if os.path.exists(external):
        return external
    return os.path.join(bundle_dir(), *parts)


def user_data_path(filename: str) -> str:
    """Returns a writable path for persistent user data such as settings.json."""
    preferred_dir = app_dir()
    if os.access(preferred_dir, os.W_OK):
        return os.path.join(preferred_dir, filename)
    appdata = os.environ.get('APPDATA') or os.path.expanduser('~')
    fallback_dir = os.path.join(appdata, 'CyberSafeChallenges')
    os.makedirs(fallback_dir, exist_ok=True)
    return os.path.join(fallback_dir, filename)


def resolve_toml_candidates(filename: str) -> list:
    """Returns candidate paths for a game TOML file in priority order."""
    candidates = [
        os.path.join(app_dir(), filename),
        os.path.join(app_dir(), 'assets', filename),
        os.path.join(bundle_dir(), 'assets', filename),
    ]
    seen = []
    for path in candidates:
        norm = os.path.normpath(path)
        if norm not in seen:
            seen.append(norm)
    return seen


def resolve_toml_path(filename: str) -> str:
    """Locates a game TOML file beside the executable, in assets/, or bundled."""
    candidates = resolve_toml_candidates(filename)
    for path in candidates:
        if os.path.exists(path):
            return path
    return candidates[-1]


def load_toml(filename: str) -> dict:
    """Loads a game TOML file, falling back to built-in project defaults if missing or invalid."""
    for path in resolve_toml_candidates(filename):
        if not os.path.exists(path):
            continue
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = toml.load(f)
            if isinstance(data, dict) and data:
                return data
        except Exception as e:
            print(f"Error loading {path}, trying fallback: {e}")

    embedded = DEFAULT_TOML_CONTENT.get(filename)
    if embedded:
        try:
            return toml.loads(embedded)
        except Exception as e:
            print(f"Error loading built-in fallback for {filename}: {e}")
    return {}


def get_emoji_font() -> str:
    """Returns path to system emoji font if available (e.g. Segoe UI Emoji on Windows)."""
    win_emoji_font = r'C:\Windows\Fonts\seguiemj.ttf'
    if os.path.exists(win_emoji_font):
        return win_emoji_font
    return 'Roboto'


def validate_schema(data: dict, required_keys: list) -> bool:
    """Checks if the data dictionary contains all required keys."""
    return all(key in data for key in required_keys)


class BackgroundMixin:
    def update_rect(self, instance, value):
        if hasattr(self, 'rect') and self.rect:
            self.rect.pos = instance.pos
            self.rect.size = instance.size

    def set_background(self, color: tuple):
        with self.canvas.before:
            Color(*color)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_rect, size=self.update_rect)

    def set_border(self, color: tuple, width: int = 2):
        with self.canvas.after:
            self.border_color_instr = Color(*color)
            self.border_line = Line(rectangle=(self.x, self.y, self.width, self.height), width=width)
        self.bind(pos=self.update_border, size=self.update_border)

    def update_border(self, instance, value):
        if hasattr(self, 'border_line') and self.border_line:
            self.border_line.rectangle = (instance.x, instance.y, instance.width, instance.height)
