from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from utils import load_toml, BackgroundMixin
import palette

class ConnectionsGameScreen(Screen, BackgroundMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        self.config = load_toml('connections_game.toml')

        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=10)
        self.grid = GridLayout(cols=3, spacing=10, size_hint=(None, None), size=(560, 380), pos_hint={'center_x': 0.5})

        self.layout.add_widget(self.grid)
        self.add_widget(self.layout)
