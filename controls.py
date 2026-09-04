"""Global floating control bar for CyberSafe Challenges.

Includes always-present icons in the top-right corner:
- Music mute toggle (🎵 / 🔇)
- Sound Effects toggle (🔔 / 🔕)
- Text font size adjustment (A- / A+)
- Pronunciation helper trigger
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.metrics import dp, sp
from widgets import IconButton, icon_markup
import palette
import settings
from audio import audio_mgr


class GlobalControlBar(BoxLayout):
    def __init__(self, **kwargs):
        kwargs.setdefault('orientation', 'horizontal')
        kwargs.setdefault('size_hint', (None, None))
        kwargs.setdefault('size', (dp(160), dp(48)))
        kwargs.setdefault('spacing', dp(10))
        kwargs.setdefault('padding', [dp(5), dp(5)])
        super().__init__(**kwargs)

        # Music mute button
        is_music = settings.get_setting('music_enabled', True)
        self.music_btn = IconButton(
            icon='🎵' if is_music else '🔇',
            diameter=dp(42),
            face_color=palette.PURPLE if is_music else palette.GREY
        )
        self.music_btn.bind(on_release=self._toggle_music)

        # Sound effects button
        is_sfx = settings.get_setting('sfx_enabled', True)
        self.sfx_btn = IconButton(
            icon='🔔' if is_sfx else '🔕',
            diameter=dp(42),
            face_color=palette.TEAL if is_sfx else palette.GREY
        )
        self.sfx_btn.bind(on_release=self._toggle_sfx)

        # Font size adjustment button
        self.font_btn = IconButton(
            icon='🔤',
            diameter=dp(42),
            face_color=palette.ORANGE
        )
        self.font_btn.bind(on_release=self._cycle_font)

        self.add_widget(self.music_btn)
        self.add_widget(self.sfx_btn)
        self.add_widget(self.font_btn)

    def _toggle_music(self, instance):
        audio_mgr.play_sfx('click')
        enabled = settings.toggle_music()
        self.music_btn.icon = '🎵' if enabled else '🔇'
        self.music_btn.face_color = palette.PURPLE if enabled else palette.GREY

    def _toggle_sfx(self, instance):
        audio_mgr.play_sfx('click')
        enabled = settings.toggle_sfx()
        self.sfx_btn.icon = '🔔' if enabled else '🔕'
        self.sfx_btn.face_color = palette.TEAL if enabled else palette.GREY

    def _cycle_font(self, instance):
        audio_mgr.play_sfx('click')
        new_scale = settings.cycle_font_scale()
