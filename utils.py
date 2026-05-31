from kivy.graphics import Color, Rectangle
import toml
import os


def load_toml(filename):
    path = os.path.join('assets', filename)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return toml.load(f)
    except Exception as e:
        print(f"Error loading {filename}: {e}")
        return {}


class BackgroundMixin:
    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def set_background(self, color):
        with self.canvas.before:
            Color(*color)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_rect, size=self.update_rect)
