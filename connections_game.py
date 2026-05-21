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

        self.selected = []
        self.items = []

    def on_enter(self):
        self.reset_game()

    def reset_game(self):
        self.selected = []
        self.grid.clear_widgets()
        self.items = []
        
        for cat_idx, cat in enumerate(self.config['categories']):
            for item_text in cat['items']:
                self.items.append({'text': item_text, 'category': cat_idx})

        for i, item in enumerate(self.items):
            btn = Button(
                text=item['text'],
                background_normal='',
                background_color=palette.LIGHT_GREY,
                color=palette.TEXT,
                font_size=20
            )
            btn.bind(on_release=lambda x, idx=i: self.handle_click(idx, x))
            self.grid.add_widget(btn)

    def handle_click(self, idx, btn):
        if idx in self.selected:
            self.selected.remove(idx)
            btn.background_color = palette.LIGHT_GREY
        elif len(self.selected) < 3:
            self.selected.append(idx)
            btn.background_color = palette.GREY
            
        if len(self.selected) == 3:
            self.check_match()

    def check_match(self):
        cats = [self.items[i]['category'] for i in self.selected]
        if cats[0] == cats[1] == cats[2]:
            print("Match found!")
        self.selected = []
