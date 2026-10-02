"""CyberSafe Challenges ΓÇö Main Entry Point.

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
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from menu import MainMenuScreen, AboutScreen
from chat_game import ChatGameScreen
from connections_game import ConnectionsGameScreen
from sort_game import SortGameScreen
from win_screen import WinScreen
import theme
import audio


class CyberSafeApp(App):
    title = "CyberSafe Challenges - Costa Rica 6th Grade"
    icon = "assets/images/logo_banner.png"
    version = "0.2.0"
    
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
        
        return sm

    def on_start(self):
        audio.audio_mgr.play_music()

    def on_stop(self):
        audio.audio_mgr.stop_music()


if __name__ == '__main__':
    CyberSafeApp().run()
