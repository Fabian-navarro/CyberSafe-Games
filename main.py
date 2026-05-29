from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from menu import MainMenuScreen

class CyberSafeApp(App):
    def build(self):
        sm = ScreenManager()
        sm.last_game_screen = 'menu'
        sm.add_widget(MainMenuScreen(name='menu'))
        return sm

if __name__ == '__main__':
    CyberSafeApp().run()
