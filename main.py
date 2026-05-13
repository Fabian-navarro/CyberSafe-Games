from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from utils import BackgroundMixin
import palette

class RootWidget(BoxLayout, BackgroundMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)

class CyberSafeApp(App):
    def build(self):
        return RootWidget()

if __name__ == '__main__':
    CyberSafeApp().run()
