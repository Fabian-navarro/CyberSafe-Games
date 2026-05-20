from kivy.uix.screenmanager import Screen
from kivy.uix.label import Label
from utils import BackgroundMixin
import palette

class WinScreen(Screen, BackgroundMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        self.add_widget(Label(text="You Win!", color=palette.GREEN, font_size=50))
