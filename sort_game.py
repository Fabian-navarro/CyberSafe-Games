import random
from kivy.uix.screenmanager import Screen
from kivy.uix.modalview import ModalView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle, Rectangle, Line
from kivy.clock import Clock
from kivy.core.window import Window
from utils import load_toml, BackgroundMixin
from win_screen import WinPopup
import palette

class ItemExplanationPopup(ModalView):
    """A popup showing educational explanation when a sorted item is tapped."""
    def __init__(self, text, explanation, **kwargs):
        super().__init__(
            size_hint=(0.65, 0.42),
            auto_dismiss=True,
            background='',
            background_color=(0, 0, 0, 0.6),
            **kwargs
        )
        self.box = BoxLayout(orientation='vertical', padding=[25, 20], spacing=15)
        with self.box.canvas.before:
            Color(0.12, 0.16, 0.23, 0.95)
            self.bg_rect = RoundedRectangle(pos=self.box.pos, size=self.box.size, radius=[16])
            Color(*palette.CYAN)
            self.border_line = Line(rounded_rectangle=(self.box.x, self.box.y, self.box.width, self.box.height, 16), width=2)
        self.box.bind(pos=self._update_rect, size=self._update_rect)

        title_lbl = Label(
            text=f"“{text}”",
            font_size=17,
            bold=True,
            color=palette.CYAN,
            size_hint_y=0.3,
            halign='center',
            valign='middle'
        )
        title_lbl.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))

        exp_lbl = Label(
            text=f"💡 Safety Rule:\n{explanation}",
            font_size=15,
            color=palette.WHITE,
            size_hint_y=0.5,
            halign='center',
            valign='middle'
        )
        exp_lbl.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))

        close_lbl = Label(
            text="Tap anywhere to close",
            font_size=12,
            italic=True,
            color=palette.LIGHT_GREY,
            size_hint_y=0.2,
            halign='center',
            valign='middle'
        )

        self.box.add_widget(title_lbl)
        self.box.add_widget(exp_lbl)
        self.box.add_widget(close_lbl)
        self.add_widget(self.box)

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size
        self.border_line.rounded_rectangle = (instance.x, instance.y, instance.width, instance.height, 16)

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

    def set_hover(self, hover: bool):
        if hasattr(self, 'border_line'):
            if hover:
                self.border_line.width = 5
                if hasattr(self, 'border_color_instr'):
                    self.border_color_instr.rgba = palette.GOLD
            else:
                self.border_line.width = 3
                if hasattr(self, 'border_color_instr'):
                    self.border_color_instr.rgba = palette.BLACK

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
            btn.explanation = item.get('explanation', "Always follow cyber safety best practices!")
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
            self.dragging_widget.explanation = getattr(instance, 'explanation', "")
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
            
            # Visual feedback & glowing hover border for zones
            if self.good_zone.collide_point(*touch.pos):
                self.good_zone.bg_color.rgba = (*palette.GREEN[:3], 0.7)
                self.good_zone.set_hover(True)
                self.bad_zone.set_hover(False)
            else:
                self.good_zone.bg_color.rgba = palette.GREEN
                self.good_zone.set_hover(False)

            if self.bad_zone.collide_point(*touch.pos):
                self.bad_zone.bg_color.rgba = (*palette.RED[:3], 0.7)
                self.bad_zone.set_hover(True)
                if not self.good_zone.collide_point(*touch.pos):
                    self.good_zone.set_hover(False)
            else:
                self.bad_zone.bg_color.rgba = palette.RED
                if not self.good_zone.collide_point(*touch.pos):
                    self.bad_zone.set_hover(False)

            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if touch.grab_current is self and self.dragging_widget:
            touch.ungrab(self)
            
            # Reset zone colors and hover borders
            self.good_zone.bg_color.rgba = palette.GREEN
            self.bad_zone.bg_color.rgba = palette.RED
            self.good_zone.set_hover(False)
            self.bad_zone.set_hover(False)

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
        original_btn = self.dragging_widget.original_btn
        explanation = getattr(self.dragging_widget, 'explanation', "Follow online safety best practices!")
        text = self.dragging_widget.text

        original_btn.parent.remove_widget(original_btn)

        new_btn = Button(
            text=text,
            size_hint_y=None,
            height=50,
            font_size=13,
            halign='center',
            valign='middle',
            background_normal='',
            background_color=(0, 0, 0, 0.2),
            color=palette.WHITE
        )
        new_btn.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))
        new_btn.bind(on_release=lambda x: ItemExplanationPopup(text, explanation).open())

        zone.items_list.add_widget(new_btn)
        self.feedback_label.text = "Correct! (Tap item for tip)"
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
