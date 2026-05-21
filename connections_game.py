from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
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

    def on_enter(self):
        self.reset_game()

    def reset_game(self):
        self.grid.clear_widgets()
        for cat in self.config['categories']:
            for item_text in cat['items']:
                btn = Button(
                    text=item_text,
                    background_normal='',
                    background_color=palette.LIGHT_GREY,
                    color=palette.TEXT,
                    font_size=20
                )
                self.grid.add_widget(btn)
