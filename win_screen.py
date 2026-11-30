from kivy.uix.screenmanager import Screen
from kivy.uix.modalview import ModalView
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.animation import Animation
from kivy.metrics import dp, sp
from utils import BackgroundMixin, get_emoji_font
from widgets import Card, CandyButton, TitleLabel, SmartImage, mixed_markup
from effects import ConfettiCelebration, punch_animation
from audio import audio_mgr
import palette
from theme import DISPLAY_FONT, BODY_FONT, EMOJI_FONT


class WinPopup(ModalView):
    """A modal popup shown on top of the game when completed."""
    def __init__(self, game_screen, **kwargs):
        super().__init__(
            size_hint=(0.7, 0.55),
            auto_dismiss=False,
            background='',
            background_color=(0, 0, 0, 0.7),
            **kwargs
        )
        self.game_screen = game_screen

        # Float container for layering confetti behind card
        root = FloatLayout()

        # Confetti Celebration
        self.confetti = ConfettiCelebration(size_hint=(1, 1))
        root.add_widget(self.confetti)

        self.content_box = Card(
            orientation='vertical',
            size_hint=(0.88, 0.85),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            padding=[dp(30), dp(25), dp(30), dp(25)],
            spacing=dp(15),
            bg_color=(0.12, 0.16, 0.23, 0.96),
            elevation=dp(16),
            opacity=0
        )

        header_box = BoxLayout(orientation='horizontal', size_hint_y=0.35, spacing=dp(12))
        trophy = SmartImage(
            icon='🏆',
            size_hint=(None, None),
            size=(dp(60), dp(60)),
            voice_text="Champion trophy",
        )
        
        title = TitleLabel(
            text=mixed_markup("CHAMPION! ⭐"),
            markup=True,
            font_size=sp(36),
            color=palette.GOLD,
            halign='left',
            valign='middle'
        )
        header_box.add_widget(trophy)
        header_box.add_widget(title)
        self.content_box.add_widget(header_box)

        subtitle = Label(
            text="Awesome work! You finished this online safety challenge!\nSelect Play Again to retry, or Main Menu to pick another game.",
            font_name=BODY_FONT,
            font_size=sp(16),
            color=palette.WHITE,
            bold=True,
            size_hint_y=0.35,
            halign='center',
            valign='middle'
        )
        subtitle.bind(width=lambda s, w: s.setter('text_size')(s, (w - dp(20), None)))
        self.content_box.add_widget(subtitle)

        btn_layout = BoxLayout(orientation='horizontal', spacing=dp(20), size_hint_y=0.3)
        
        play_again_btn = CandyButton(
            caption="🔄 Play Again",
            face_color=palette.GREEN,
            font_size=sp(18)
        )
        play_again_btn.bind(on_release=self.play_again)

        menu_btn = CandyButton(
            caption="🏠 Main Menu",
            face_color=palette.BLUE,
            font_size=sp(18)
        )
        menu_btn.bind(on_release=self.go_to_menu)
        
        btn_layout.add_widget(play_again_btn)
        btn_layout.add_widget(menu_btn)
        self.content_box.add_widget(btn_layout)

        root.add_widget(self.content_box)
        self.add_widget(root)

    def on_open(self):
        audio_mgr.play_sfx('win')
        anim = Animation(opacity=1, duration=0.4, t='out_quad')
        anim.start(self.content_box)
        punch_animation(self.content_box, scale=1.05)

    def on_dismiss(self):
        if hasattr(self, 'confetti'):
            self.confetti.stop()

    def go_to_menu(self, instance):
        audio_mgr.play_sfx('click')
        self.dismiss()
        if self.game_screen and self.game_screen.manager:
            self.game_screen.manager.current = 'menu'

    def play_again(self, instance):
        audio_mgr.play_sfx('click')
        self.dismiss()
        if self.game_screen and hasattr(self.game_screen, 'reset_game'):
            self.game_screen.reset_game()


class WinScreen(Screen, BackgroundMixin):
    """Legacy screen kept for compatibility."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        self.layout = FloatLayout()
        self.add_widget(self.layout)
