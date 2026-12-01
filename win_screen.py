from kivy.uix.screenmanager import Screen
from kivy.uix.modalview import ModalView
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.animation import Animation
from kivy.metrics import dp, sp
from utils import BackgroundMixin, get_emoji_font
from widgets import Card, CandyButton, TitleLabel, SmartImage, mixed_markup
from effects import ConfettiCelebration, punch_animation
from audio import audio_mgr
import palette
from theme import DISPLAY_FONT, BODY_FONT, EMOJI_FONT, apply_current_font_scale


class WinPopup(ModalView):
    """A modal popup shown on top of the game when completed."""
    def __init__(self, game_screen, **kwargs):
        super().__init__(
            size_hint=(0.76, 0.62),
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
            size_hint=(0.90, 0.88),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            padding=[dp(28), dp(22), dp(28), dp(22)],
            spacing=dp(14),
            bg_color=(0.12, 0.16, 0.23, 0.96),
            elevation=dp(16),
            opacity=0
        )

        header_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(68), spacing=dp(12))
        trophy = SmartImage(
            icon='🏆',
            size_hint=(None, None),
            size=(dp(60), dp(60)),
            pos_hint={'center_y': 0.5},
            voice_text="Champion trophy",
        )
        
        title = TitleLabel(
            text=mixed_markup("CHAMPION! ⭐"),
            markup=True,
            font_size=sp(34),
            color=palette.GOLD,
            halign='left',
            valign='middle'
        )
        title.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w, 1), None)),
            texture_size=lambda s, ts: setattr(header_box, 'height', max(dp(64), ts[1] + dp(12))),
        )
        header_box.add_widget(trophy)
        header_box.add_widget(title)
        self.content_box.add_widget(header_box)

        sub_scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        sub_box = BoxLayout(orientation='vertical', size_hint_y=None)
        sub_box.bind(minimum_height=sub_box.setter('height'))
        subtitle = Label(
            text="Awesome work! You finished this online safety challenge!\nSelect Play Again to retry, or Main Menu to pick another game.",
            font_name=BODY_FONT,
            font_size=sp(16),
            color=palette.WHITE,
            bold=True,
            size_hint_y=None,
            height=dp(60),
            halign='center',
            valign='middle'
        )
        subtitle.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(16), 1), None)),
            texture_size=lambda s, ts: setattr(s, 'height', max(dp(48), ts[1] + dp(12))),
        )
        sub_box.add_widget(subtitle)
        sub_scroll.add_widget(sub_box)
        self.content_box.add_widget(sub_scroll)

        btn_layout = BoxLayout(orientation='horizontal', spacing=dp(18), size_hint_y=None, height=dp(58))
        
        play_again_btn = CandyButton(
            caption="🔄 Play Again",
            face_color=palette.GREEN,
            font_size=sp(18),
            size_hint_y=None,
            height=dp(54),
            min_height=dp(52),
            grow=True,
        )
        play_again_btn.bind(on_release=self.play_again)

        menu_btn = CandyButton(
            caption="🏠 Main Menu",
            face_color=palette.BLUE,
            font_size=sp(18),
            size_hint_y=None,
            height=dp(54),
            min_height=dp(52),
            grow=True,
        )
        menu_btn.bind(on_release=self.go_to_menu)

        def _sync_btn_row(*_):
            btn_layout.height = max(play_again_btn.height, menu_btn.height)

        play_again_btn.bind(height=_sync_btn_row)
        menu_btn.bind(height=_sync_btn_row)
        
        btn_layout.add_widget(play_again_btn)
        btn_layout.add_widget(menu_btn)
        self.content_box.add_widget(btn_layout)

        root.add_widget(self.content_box)
        self.add_widget(root)
        apply_current_font_scale(self)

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
