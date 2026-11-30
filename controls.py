"""Global floating control bar for CyberSafe Challenges.

Includes always-present icons in the top-right corner of every screen:
- Hover voiceover TTS mute toggle (🗣️ / 🤫) — on by default
- Music mute toggle (🎵 / 🔇)
- Sound Effects toggle (🔔 / 🔕)
- Text font size adjustment (🔤)
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.metrics import dp
from widgets import IconButton
import palette
import settings
import theme
from audio import audio_mgr
from voiceover import hover_voiceover, voiceover_mgr


class GlobalControlBar(BoxLayout):
    def __init__(self, **kwargs):
        kwargs.setdefault('orientation', 'horizontal')
        kwargs.setdefault('size_hint', (None, None))
        kwargs.setdefault('size', (dp(208), dp(48)))
        kwargs.setdefault('spacing', dp(8))
        kwargs.setdefault('padding', [dp(5), dp(5)])
        super().__init__(**kwargs)

        # Hover Voiceover (TTS) mute button — enabled by default
        self.voiceover_btn = IconButton(
            diameter=dp(42),
            face_color=palette.BLUE,
        )
        self.voiceover_btn.voice_text = (
            lambda: "Mute voiceover"
            if settings.get_setting('voiceover_enabled', True)
            else "Turn on voiceover"
        )
        self.voiceover_btn.bind(on_release=self._toggle_voiceover)

        # Music mute button
        self.music_btn = IconButton(
            diameter=dp(42),
            face_color=palette.PURPLE,
        )
        self.music_btn.voice_text = (
            lambda: "Mute background music"
            if settings.get_setting('music_enabled', True)
            else "Turn on background music"
        )
        self.music_btn.bind(on_release=self._toggle_music)

        # Sound effects button
        self.sfx_btn = IconButton(
            diameter=dp(42),
            face_color=palette.TEAL,
        )
        self.sfx_btn.voice_text = (
            lambda: "Mute sound effects"
            if settings.get_setting('sfx_enabled', True)
            else "Turn on sound effects"
        )
        self.sfx_btn.bind(on_release=self._toggle_sfx)

        # Font size adjustment button
        self.font_btn = IconButton(
            icon='🔤',
            diameter=dp(42),
            face_color=palette.ORANGE,
        )
        self.font_btn.voice_text = (
            lambda: f"Change text size, currently {theme.get_font_scale_label()}"
        )
        self.font_btn.bind(on_release=self._cycle_font)

        self.add_widget(self.voiceover_btn)
        self.add_widget(self.music_btn)
        self.add_widget(self.sfx_btn)
        self.add_widget(self.font_btn)

        self._sync_all_buttons()
        settings.add_setting_listener(self._on_setting_changed)

    def _sync_all_buttons(self):
        self._apply_voiceover_visual(settings.get_setting('voiceover_enabled', True))
        self._apply_music_visual(settings.get_setting('music_enabled', True))
        self._apply_sfx_visual(settings.get_setting('sfx_enabled', True))

    def _apply_voiceover_visual(self, enabled: bool):
        self.voiceover_btn.icon = '🗣️' if enabled else '🤫'
        self.voiceover_btn.face_color = palette.BLUE if enabled else palette.GREY

    def _apply_music_visual(self, enabled: bool):
        self.music_btn.icon = '🎵' if enabled else '🔇'
        self.music_btn.face_color = palette.PURPLE if enabled else palette.GREY

    def _apply_sfx_visual(self, enabled: bool):
        self.sfx_btn.icon = '🔔' if enabled else '🔕'
        self.sfx_btn.face_color = palette.TEAL if enabled else palette.GREY

    def _on_setting_changed(self, key, value):
        if key == 'voiceover_enabled':
            self._apply_voiceover_visual(bool(value))
        elif key == 'music_enabled':
            self._apply_music_visual(bool(value))
        elif key == 'sfx_enabled':
            self._apply_sfx_visual(bool(value))

    def _toggle_voiceover(self, instance):
        audio_mgr.play_sfx('click')
        enabled = settings.toggle_voiceover()
        if enabled:
            hover_voiceover.suppress_widget(self.voiceover_btn)
            voiceover_mgr.speak("Voiceover on")
        else:
            hover_voiceover.reset()
            voiceover_mgr.stop()

    def _toggle_music(self, instance):
        audio_mgr.play_sfx('click')
        settings.toggle_music()

    def _toggle_sfx(self, instance):
        audio_mgr.play_sfx('click')
        settings.toggle_sfx()

    def _cycle_font(self, instance):
        audio_mgr.play_sfx('click')
        new_scale = settings.cycle_font_scale()
        label = theme.get_font_scale_label(new_scale)
        hover_voiceover.suppress_widget(self.font_btn)
        voiceover_mgr.speak(f"Text size: {label}")
