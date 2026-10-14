from kivy.graphics import Color, Rectangle, Line
import toml
import os


def load_toml(filename: str) -> dict:
    path = os.path.join('assets', filename)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return toml.load(f)
    except Exception as e:
        print(f"Error loading {filename}: {e}")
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
