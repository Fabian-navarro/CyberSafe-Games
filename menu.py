from kivy.uix.screenmanager import Screen
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from utils import BackgroundMixin
import palette

class MainMenuScreen(Screen, BackgroundMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        
        layout = BoxLayout(orientation='vertical', padding=50, spacing=20)
        
        title = Label(
            text="Select a Game",
            font_size=60,
            color=palette.GREEN,
            size_hint=(1, 0.4)
        )
        layout.add_widget(title)
        
        self.btn_layout = BoxLayout(orientation='vertical', spacing=10, size_hint=(1, 0.6))
        self.btn_layout.add_widget(self.create_button("Chat Game"))
        self.btn_layout.add_widget(self.create_button("Connections Game"))
        self.btn_layout.add_widget(self.create_button("Sort Game"))
        layout.add_widget(self.btn_layout)
        
        self.add_widget(layout)

    def create_button(self, text):
        btn = Button(
            text=text,
            size_hint=(None, None),
            size=(300, 65),
            pos_hint={'center_x': 0.5},
            background_normal='',
            background_color=palette.BUTTON_BG,
            font_size=30,
            color=palette.WHITE
        )
        return btn
