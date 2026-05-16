from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle
from kivy.core.window import Window
from utils import BackgroundMixin
import palette

class ChatMessage(BoxLayout):
    def __init__(self, text, color, align, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.padding = [0, 0, 0, 12]

        if align == 'right':
            self.add_widget(BoxLayout()) # Spacer

        self.bubble = Label(
            text=text,
            size_hint=(None, None),
            padding=[15, 12],
            color=palette.WHITE,
            valign='middle',
            halign='left'
        )
        self.bubble.bind(width=lambda s, w: s.setter('text_size')(s, (w, None)))
        self.bubble.bind(texture_size=self._update_size)

        with self.bubble.canvas.before:
            Color(*color)
            self.bg_rect = RoundedRectangle(pos=self.bubble.pos, size=self.bubble.size, radius=[18])
        self.bubble.bind(pos=self._update_rect, size=self._update_rect)

        self.add_widget(self.bubble)

        if align == 'left':
            self.add_widget(BoxLayout()) # Spacer

    def _update_size(self, instance, value):
        instance.width = min(Window.width * 0.7, value[0] + 30)
        instance.height = value[1] + 24
        self.height = instance.height + self.padding[3]

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size

class ChatGameScreen(Screen, BackgroundMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
