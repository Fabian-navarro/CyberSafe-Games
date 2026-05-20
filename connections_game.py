from kivy.uix.screenmanager import Screen
from utils import BackgroundMixin
import palette

class ConnectionsGameScreen(Screen, BackgroundMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
