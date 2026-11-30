"""Main Menu Screen for CyberSafe Challenges.

Features:
- Playful gradient background
- Floating global control bar (Music mute, SFX, Font size)
- Chunky candy 3D action buttons
- Fun mascots and game preview icons
"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.metrics import dp, sp
from widgets import GradientBackground, CandyButton, TitleLabel, AppLabel, Card, SmartImage, mixed_markup
from controls import GlobalControlBar
from audio import audio_mgr
import palette
from theme import DISPLAY_FONT, BODY_FONT


class MainMenuScreen(Screen, GradientBackground):
    """The entry point screen of the application where users select a game."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_gradient(*palette.MENU_GRADIENT)

        root = FloatLayout()

        # Center Card Container
        center_card = Card(
            orientation='vertical',
            size_hint=(None, None),
            size=(dp(680), dp(540)),
            pos_hint={'center_x': 0.5, 'center_y': 0.46},
            padding=[dp(35), dp(26)],
            spacing=dp(14),
            bg_color=(1, 1, 1, 0.95),
            elevation=dp(12)
        )

        # Title with Shield Mascot
        title_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(72), spacing=dp(15))
        shield_icon = SmartImage(
            icon='🛡️',
            size_hint=(None, None),
            size=(dp(70), dp(70)),
            voice_text="CyberSafe Shield",
        )
        
        title = TitleLabel(
            text="CyberSafe Challenges",
            font_size=sp(42),
            color=palette.INK,
            size_hint_y=None,
            height=dp(68),
            halign='left',
            valign='middle'
        )
        title_box.add_widget(shield_icon)
        title_box.add_widget(title)
        center_card.add_widget(title_box)

        subtitle = AppLabel(
            text="Choose a game below to practice staying safe online!",
            font_size=sp(17),
            bold=True,
            color=palette.INK_SOFT,
            size_hint_y=None,
            height=dp(30),
            halign='center',
            valign='middle'
        )
        center_card.add_widget(subtitle)

        # Game Selection Buttons
        btn_layout = BoxLayout(orientation='vertical', spacing=dp(14), size_hint=(1, 1))
        
        btn_layout.add_widget(self.create_game_button("💬 Chat Safety Game", "chat_game", palette.BLUE))
        btn_layout.add_widget(self.create_game_button("🧩 Connections Puzzle", "connections_game", palette.ORANGE))
        btn_layout.add_widget(self.create_game_button("🎯 Sort the Practices", "sort_game", palette.GREEN))
        btn_layout.add_widget(self.create_game_button("ℹ️ About the Project", "about", palette.PURPLE))
        
        center_card.add_widget(btn_layout)
        root.add_widget(center_card)

        # Top Control Bar added last so it stays above all content
        self.control_bar = GlobalControlBar(
            pos_hint={'right': 0.98, 'top': 0.98}
        )
        root.add_widget(self.control_bar)
        self.add_widget(root)

    def on_enter(self):
        audio_mgr.play_music()

    def create_game_button(self, caption, screen_name, face_color):
        btn = CandyButton(
            caption=caption,
            face_color=face_color,
            size_hint=(1, None),
            height=dp(64),
            font_size=sp(22)
        )
        btn.bind(on_release=lambda x: self.change_screen(screen_name))
        return btn

    def change_screen(self, screen_name):
        audio_mgr.play_sfx('click')
        self.manager.current = screen_name


class AboutScreen(Screen, GradientBackground):
    """Screen providing information about the project and its purpose."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_gradient(*palette.ABOUT_GRADIENT)

        root = FloatLayout()

        # Center Card
        card = Card(
            orientation='vertical',
            size_hint=(None, None),
            size=(dp(620), dp(440)),
            pos_hint={'center_x': 0.5, 'center_y': 0.48},
            padding=[dp(35), dp(30)],
            spacing=dp(25),
            bg_color=(1, 1, 1, 0.95),
            elevation=dp(12)
        )

        title = TitleLabel(text="About CyberSafe Games", font_size=sp(36), color=palette.PURPLE)
        
        content = AppLabel(
            text=mixed_markup(
                "CyberSafe Challenges helps 6th-grade students practice making\n"
                "smart, safe choices online through three fun mini-games:\n"
                "Chat Safety, Connections Puzzle, and Sort the Practices.\n\n"
                "🇨🇷 Built for Costa Rican classroom lessons  •  Version 0.3.0"
            ),
            markup=True,
            font_name=BODY_FONT,
            font_size=sp(18),
            color=palette.INK,
            halign='center',
            valign='middle'
        )
        
        back_btn = CandyButton(
            caption="⬅️ Back to Menu",
            face_color=palette.BLUE,
            size_hint=(None, None),
            size=(dp(220), dp(55)),
            pos_hint={'center_x': 0.5}
        )
        back_btn.bind(on_release=lambda x: self.change_screen('menu'))
        
        card.add_widget(title)
        card.add_widget(content)
        card.add_widget(back_btn)
        
        root.add_widget(card)

        # Top Control Bar added last so it stays above all content
        self.control_bar = GlobalControlBar(
            pos_hint={'right': 0.98, 'top': 0.98}
        )
        root.add_widget(self.control_bar)
        self.add_widget(root)

    def change_screen(self, screen_name):
        audio_mgr.play_sfx('click')
        self.manager.current = screen_name
