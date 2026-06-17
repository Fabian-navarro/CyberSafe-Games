import random
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle, Line
from kivy.clock import Clock
from kivy.core.window import Window
from utils import load_toml, BackgroundMixin
from win_screen import WinPopup
import palette

class DropZone(BoxLayout, BackgroundMixin):
    def __init__(self, title, color, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 15
        self.spacing = 10
        self.size_hint = (0.3, 1)
        self.is_good = False
        self.set_background(color)
        self.set_border(palette.BLACK, width=3)
        self.bg_color = self.canvas.before.children[0] # Color instruction

        label = Label(text=title, font_size=32, bold=True, color=palette.WHITE, size_hint_y=None, height=60)
        self.add_widget(label)
        
        self.items_list = BoxLayout(orientation='vertical', spacing=5)
        self.add_widget(self.items_list)

class SortGameScreen(Screen, BackgroundMixin):
    """A drag-and-drop game for sorting safety practices into zones."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        self.sentences_data = load_toml('sort_game.toml')['sentences']

        self.layout = BoxLayout(orientation='horizontal', padding=40, spacing=20)

        self.good_zone = DropZone("Good Practices", palette.GREEN)
        self.good_zone.is_good = True

        center = BoxLayout(orientation='vertical', size_hint=(0.4, 1), padding=[0, 20, 0, 20], spacing=20)
        title = Label(text="Sort the Sentences", font_size=40, color=palette.TEXT, size_hint_y=None, height=100)
        instructions = Label(text="Drag items to the correct zone", font_size=20, color=palette.GREY, size_hint_y=None, height=40)
        self.sentence_container = BoxLayout(orientation='vertical', spacing=10)
        self.feedback_label = Label(text="", font_size=24, size_hint_y=None, height=40)
        center.add_widget(title)
        center.add_widget(instructions)
        center.add_widget(self.feedback_label)
        center.add_widget(self.sentence_container)

        self.bad_zone = DropZone("Bad Practices", palette.RED)
        self.bad_zone.is_good = False

        self.layout.add_widget(self.good_zone)
        self.layout.add_widget(center)
        self.layout.add_widget(self.bad_zone)
        self.add_widget(self.layout)

        self.dragging_widget = None
        self.drag_offset = (0, 0)
        self.count = 0

    def on_enter(self):
        self.reset_game()

    def reset_game(self):
        self.good_zone.items_list.clear_widgets()
        self.bad_zone.items_list.clear_widgets()
        self.sentence_container.clear_widgets()
        
        sentences = list(self.sentences_data)
        random.shuffle(sentences)
        
        self.count = len(sentences)
        for item in sentences:
            btn = Button(
                text=item['text'],
                size_hint_y=None,
                height=55,
                padding=[10, 5],
                halign='center',
                valign='middle',
                font_size=15,
                background_normal='',
                background_color=palette.GREY,
                color=palette.WHITE
            )
            btn.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))
            btn.is_good = item['is_good']
            btn.bind(on_touch_down=self.on_sentence_touch_down)
            self.sentence_container.add_widget(btn)

    def on_sentence_touch_down(self, instance, touch):
        if self.dragging_widget:
            return False
            
        if instance.collide_point(*touch.pos):
            pos_in_window = instance.to_window(*instance.pos)
            self.drag_offset = (pos_in_window[0] - touch.x,
                               pos_in_window[1] - touch.y)

            self.dragging_widget = Button(
                text=instance.text,
                size_hint=(None, None),
                size=instance.size,
                pos=pos_in_window,
                background_normal='',
                background_color=(*palette.LIGHT_GREY[:3], 0.7),
                color=palette.WHITE
            )
            self.dragging_widget.is_good = instance.is_good
            self.dragging_widget.original_btn = instance
            instance.opacity = 0
            self.add_widget(self.dragging_widget)
            touch.grab(self)
            return True
        return False

    def on_touch_move(self, touch):
        if touch.grab_current is self and self.dragging_widget:
            new_x = touch.x + self.drag_offset[0]
            new_y = touch.y + self.drag_offset[1]
            
            # Clamp to window
            new_x = max(0, min(Window.width - self.dragging_widget.width, new_x))
            new_y = max(0, min(Window.height - self.dragging_widget.height, new_y))
            
            self.dragging_widget.pos = (new_x, new_y)
            
            # Visual feedback for zones
            if self.good_zone.collide_point(*touch.pos):
                self.good_zone.bg_color.rgba = (*palette.GREEN[:3], 0.7)
            else:
                self.good_zone.bg_color.rgba = palette.GREEN

            if self.bad_zone.collide_point(*touch.pos):
                self.bad_zone.bg_color.rgba = (*palette.RED[:3], 0.7)
            else:
                self.bad_zone.bg_color.rgba = palette.RED

            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if touch.grab_current is self and self.dragging_widget:
            touch.ungrab(self)
            
            # Reset zone colors
            self.good_zone.bg_color.rgba = palette.GREEN
            self.bad_zone.bg_color.rgba = palette.RED

            if self.good_zone.collide_point(*touch.pos):
                if self.dragging_widget.is_good:
                    self.handle_correct_drop(self.good_zone)
                else:
                    self.return_to_origin()
            elif self.bad_zone.collide_point(*touch.pos):
                if not self.dragging_widget.is_good:
                    self.handle_correct_drop(self.bad_zone)
                else:
                    self.return_to_origin()
            else:
                self.return_to_origin()

            self.remove_widget(self.dragging_widget)
            self.dragging_widget = None
            return True
        return super().on_touch_up(touch)

    def handle_correct_drop(self, zone):
        self.dragging_widget.original_btn.parent.remove_widget(self.dragging_widget.original_btn)
        new_label = Label(
            text=self.dragging_widget.text,
            size_hint_y=None,
            height=45,
            font_size=14,
            halign='center',
            valign='middle',
            color=palette.WHITE
        )
        new_label.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))
        zone.items_list.add_widget(new_label)
        self.feedback_label.text = "Correct!"
        self.feedback_label.color = palette.GREEN
        self.count -= 1
        if self.count == 0:
            Clock.schedule_once(lambda dt: self.go_to_win(), 1)

    def return_to_origin(self):
        self.dragging_widget.original_btn.opacity = 1
        self.feedback_label.text = "Try Again!"
        self.feedback_label.color = palette.RED

    def go_to_win(self):
        WinPopup(self).open()
