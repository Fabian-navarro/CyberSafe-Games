from kivy.uix.screenmanager import Screen
from kivy.uix.modalview import ModalView
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.animation import Animation
from utils import BackgroundMixin, get_emoji_font
import palette

class WinPopup(ModalView):
    """A modal popup shown on top of the game when completed."""
    def __init__(self, game_screen, **kwargs):
        super().__init__(
            size_hint=(0.65, 0.45),
            auto_dismiss=False,
            background='',
            background_color=(0, 0, 0, 0.6),
            **kwargs
        )
        self.game_screen = game_screen

        self.content_box = BoxLayout(
            orientation='vertical',
            padding=[30, 25, 30, 25],
            spacing=20,
            opacity=0
        )
        
        with self.content_box.canvas.before:
            self.bg_color = Color(0.12, 0.16, 0.23, 0.95)
            self.bg_rect = RoundedRectangle(pos=self.content_box.pos, size=self.content_box.size, radius=[20])
            self.border_color = Color(*palette.GOLD)
            self.border_line = Line(rounded_rectangle=(self.content_box.x, self.content_box.y, self.content_box.width, self.content_box.height, 20), width=2.5)
        self.content_box.bind(pos=self._update_rect, size=self._update_rect)

        title = Label(
            text="🏆 CHAMPION!",
            font_size=44,
            font_name=get_emoji_font(),
            color=palette.GOLD,
            bold=True,
            size_hint_y=0.35,
            halign='center',
            valign='middle'
        )
        title.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))

        subtitle = Label(
            text="You've mastered this CyberSafe Challenge!",
            font_size=20,
            color=palette.WHITE,
            bold=True,
            size_hint_y=0.3,
            halign='center',
            valign='middle'
        )
        subtitle.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))
        
        self.content_box.add_widget(title)
        self.content_box.add_widget(subtitle)

        btn_layout = BoxLayout(orientation='horizontal', spacing=20, size_hint_y=0.35)
        
        play_again_btn = Button(
            text="Play Again",
            background_normal='',
            background_color=palette.VIBRANT_GREEN,
            color=palette.WHITE,
            font_size=18,
            bold=True
        )
        play_again_btn.bind(on_release=self.play_again)

        menu_btn = Button(
            text="Main Menu",
            background_normal='',
            background_color=palette.BUTTON_BG,
            color=palette.WHITE,
            font_size=18,
            bold=True
        )
        menu_btn.bind(on_release=self.go_to_menu)
        
        btn_layout.add_widget(play_again_btn)
        btn_layout.add_widget(menu_btn)
        self.content_box.add_widget(btn_layout)

        self.add_widget(self.content_box)

    def on_open(self):
        self._update_opacity(self.content_box, 0)
        anim = Animation(opacity=1, duration=0.4)
        anim.start(self.content_box)

    def _update_opacity(self, instance, value):
        self.bg_color.a = value * 0.95
        self.border_color.a = value

    def go_to_menu(self, instance):
        self.dismiss()
        if self.game_screen and self.game_screen.manager:
            self.game_screen.manager.current = 'menu'

    def play_again(self, instance):
        self.dismiss()
        if self.game_screen and hasattr(self.game_screen, 'reset_game'):
            self.game_screen.reset_game()

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size
        self.border_line.rounded_rectangle = (instance.x, instance.y, instance.width, instance.height, 20)

class WinScreen(Screen, BackgroundMixin):
    """Fallback screen shown when a user completes a game successfully."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)

        self.layout = FloatLayout()
        
        # Central content box
        self.content_box = BoxLayout(
            orientation='vertical',
            size_hint=(0.7, 0.6),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            padding=[40, 50, 40, 50],
            spacing=30
        )
        
        with self.content_box.canvas.before:
            self.bg_color = Color(*palette.WHITE)
            self.bg_rect = RoundedRectangle(pos=self.content_box.pos, size=self.content_box.size, radius=[20])
            self.border_color = Color(*palette.LIGHT_GREY)
            self.border_line = Line(rounded_rectangle=(self.content_box.x, self.content_box.y, self.content_box.width, self.content_box.height, 20), width=2)
        self.content_box.bind(pos=self._update_rect, size=self._update_rect, opacity=self._update_opacity)

        title = Label(text="CHAMPION!", font_size=64, color=palette.GREEN, bold=True)
        subtitle = Label(text="You've mastered this CyberSafe Challenge!", font_size=24, color=palette.TEXT)
        
        self.content_box.add_widget(title)
        self.content_box.add_widget(subtitle)

        btn_layout = BoxLayout(orientation='horizontal', spacing=20, size_hint_y=None, height=60)
        self.play_again_btn = Button(
            text="Play Again",
            background_normal='',
            background_color=palette.BUTTON_BG,
            color=palette.WHITE,
            font_size=20
        )
        self.play_again_btn.bind(on_release=self.play_again)

        self.menu_btn = Button(
            text="Main Menu",
            background_normal='',
            background_color=palette.GREY,
            color=palette.WHITE,
            font_size=20
        )
        self.menu_btn.bind(on_release=self.go_to_menu)
        
        btn_layout.add_widget(self.play_again_btn)
        btn_layout.add_widget(self.menu_btn)
        self.content_box.add_widget(btn_layout)

        self.layout.add_widget(self.content_box)
        self.add_widget(self.layout)

    def on_enter(self):
        self.content_box.opacity = 0
        self._update_opacity(self.content_box, 0)
        anim = Animation(opacity=1, duration=1)
        anim.start(self.content_box)

    def _update_opacity(self, instance, value):
        self.bg_color.a = value
        self.border_color.a = value

    def go_to_menu(self, instance):
        self.manager.current = 'menu'

    def play_again(self, instance):
        self.manager.current = self.manager.last_game_screen

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size
        self.border_line.rounded_rectangle = (instance.x, instance.y, instance.width, instance.height, 20)
