from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, SlideTransition
from menu import MainMenuScreen, AboutScreen
from chat_game import ChatGameScreen
from connections_game import ConnectionsGameScreen
from sort_game import SortGameScreen
from win_screen import WinScreen

class CyberSafeApp(App):
    title = "CyberSafe Challenges"
    icon = "assets/icon.png" # Placeholder icon path
    version = "0.0.1-dev"
    
    def build(self):
        sm = ScreenManager(transition=SlideTransition())
        sm.last_game_screen = 'menu'
        
        sm.add_widget(MainMenuScreen(name='menu'))
        sm.add_widget(AboutScreen(name='about'))
        sm.add_widget(ChatGameScreen(name='chat_game'))
        sm.add_widget(ConnectionsGameScreen(name='connections_game'))
        sm.add_widget(SortGameScreen(name='sort_game'))
        sm.add_widget(WinScreen(name='win_screen'))
        
        return sm

if __name__ == '__main__':
    CyberSafeApp().run()
