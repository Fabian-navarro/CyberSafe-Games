"""CyberSafe Challenges — Main Entry Point.

Configures window resolution, initializes kid-friendly typography,
and attaches background audio management.
"""
from kivy.config import Config

# Classroom-safe window configuration: 1024x600 minimum, prevent right-click touch rings
Config.set('graphics', 'width', '1024')
Config.set('graphics', 'height', '640')
Config.set('graphics', 'minimum_width', '800')
Config.set('graphics', 'minimum_height', '500')
Config.set('input', 'mouse', 'mouse,multitouch_on_demand')

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from menu import MainMenuScreen, AboutScreen
from chat_game import ChatGameScreen
from connections_game import ConnectionsGameScreen
from sort_game import SortGameScreen
from win_screen import WinScreen
import theme
import audio
import voiceover
from utils import resource_path


class CyberSafeApp(App):
    title = "CyberSafe Challenges - Costa Rica 6th Grade"
    icon = resource_path('assets', 'images', 'logo_banner.png')
    version = "0.3.0"
    
    def build(self):
        # Kid-friendly smooth fade transitions between screens
        sm = ScreenManager(transition=FadeTransition(duration=0.25))
        sm.last_game_screen = 'menu'
        
        sm.add_widget(MainMenuScreen(name='menu'))
        sm.add_widget(AboutScreen(name='about'))
        sm.add_widget(ChatGameScreen(name='chat_game'))
        sm.add_widget(ConnectionsGameScreen(name='connections_game'))
        sm.add_widget(SortGameScreen(name='sort_game'))
        sm.add_widget(WinScreen(name='win_screen'))

        sm.bind(current=self._on_screen_changed)
        return sm

    def _on_screen_changed(self, *_):
        voiceover.hover_voiceover.reset()
        voiceover.voiceover_mgr.stop()

    def on_start(self):
        audio.audio_mgr.play_music()
        theme.font_scale_mgr.attach(Window)
        voiceover.hover_voiceover.attach(Window)

    def on_stop(self):
        theme.font_scale_mgr.detach()
        voiceover.hover_voiceover.detach()
        voiceover.voiceover_mgr.shutdown()
        audio.audio_mgr.stop_music()


if __name__ == '__main__':
    CyberSafeApp().run()
