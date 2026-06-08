from kivy.uix.screenmanager import Screen
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from utils import BackgroundMixin
import palette

class MainMenuScreen(Screen, BackgroundMixin):
    """The entry point screen of the application where users select a game."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        
        layout = BoxLayout(orientation='vertical', padding=40, spacing=30)

        title = Label(
            text="CyberSafe Challenges",
            font_size=56,
            bold=True,
            color=palette.GREEN,
            size_hint=(1, 0.3)
        )
        layout.add_widget(title)

        btn_layout = BoxLayout(orientation='vertical', spacing=15, size_hint=(1, 0.7))
        btn_layout.add_widget(self.create_button("Chat Game", "chat_game"))
        btn_layout.add_widget(self.create_button("Connections Game", "connections_game"))
        btn_layout.add_widget(self.create_button("Sort Game", "sort_game"))
        btn_layout.add_widget(self.create_button("About", "about"))
        
        layout.add_widget(btn_layout)
        self.add_widget(layout)

    def create_button(self, text, screen_name):
        btn = Button(
            text=text,
            size_hint=(None, None),
            size=(300, 65),
            pos_hint={'center_x': 0.5},
            background_normal='',
            background_color=palette.BUTTON_BG,
            font_size=30,
            bold=True,
            color=palette.WHITE
        )
        btn.bind(state=self._update_btn_color)
        btn.bind(on_release=lambda x: self.change_screen(screen_name))
        return btn

    def _update_btn_color(self, instance, value):
        if value == 'down':
            instance.background_color = palette.CYAN
        else:
            instance.background_color = palette.BUTTON_BG

    def change_screen(self, screen_name):
        self.manager.current = screen_name

class AboutScreen(Screen, BackgroundMixin):
    """Screen providing information about the project and its purpose."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        
        layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        
        title = Label(text="About CyberSafe Games", font_size=40, color=palette.GREEN, bold=True)
        content = Label(
            text="Developed to help children learn about online safety\nthrough interactive mini-games.\n\nVersion 0.1.0",
            font_size=20,
            color=palette.TEXT,
            halign='center'
        )
        
        back_btn = Button(
            text="Back to Menu",
            size_hint=(None, None),
            size=(200, 50),
            pos_hint={'center_x': 0.5},
            background_normal='',
            background_color=palette.BUTTON_BG,
            color=palette.WHITE
        )
        back_btn.bind(on_release=lambda x: self.change_screen('menu'))
        
        layout.add_widget(title)
        layout.add_widget(content)
        layout.add_widget(back_btn)
        self.add_widget(layout)

    def change_screen(self, screen_name):
        self.manager.current = screen_name
