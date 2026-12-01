import random
from kivy.uix.screenmanager import Screen
from kivy.uix.modalview import ModalView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle, Rectangle, Line
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp, sp
from utils import load_toml, get_emoji_font
from win_screen import WinPopup
from widgets import GradientBackground, CandyButton, TitleLabel, Card, SmartImage, IconButton, mixed_markup
from controls import GlobalControlBar
from audio import audio_mgr
from effects import punch_animation, shake_animation
import palette
from theme import DISPLAY_FONT, BODY_FONT, EMOJI_FONT, apply_current_font_scale


class ItemExplanationPopup(ModalView):
    """A popup showing educational explanation when a sorted item is tapped."""
    def __init__(self, text, explanation, **kwargs):
        super().__init__(
            size_hint=(0.72, 0.52),
            auto_dismiss=True,
            background='',
            background_color=(0, 0, 0, 0.65),
            **kwargs
        )
        self.box = Card(
            orientation='vertical',
            padding=[dp(25), dp(20)],
            spacing=dp(14),
            bg_color=(0.12, 0.16, 0.23, 0.96),
            elevation=dp(10)
        )

        body_scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        body_col = BoxLayout(orientation='vertical', spacing=dp(14), size_hint_y=None)
        body_col.bind(minimum_height=body_col.setter('height'))

        title_lbl = Label(
            text=f"“{text}”",
            font_name=DISPLAY_FONT,
            font_size=sp(18),
            bold=True,
            color=palette.CYAN,
            size_hint_y=None,
            height=dp(36),
            halign='center',
            valign='middle'
        )
        title_lbl.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(16), 1), None)),
            texture_size=lambda s, ts: setattr(s, 'height', max(dp(32), ts[1] + dp(6))),
        )

        exp_box = BoxLayout(orientation='horizontal', size_hint_y=None, spacing=dp(12))
        bulb = SmartImage(
            icon='💡',
            size_hint=(None, None),
            size=(dp(42), dp(42)),
            pos_hint={'center_y': 0.5},
            voice_text="Safety tip",
        )
        exp_lbl = Label(
            text=f"Safety Rule:\n{explanation}",
            font_name=BODY_FONT,
            font_size=sp(15),
            color=palette.WHITE,
            size_hint_y=None,
            height=dp(50),
            halign='left',
            valign='middle'
        )
        exp_lbl.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(12), 1), None)),
            texture_size=lambda s, ts: (
                setattr(s, 'height', max(dp(44), ts[1] + dp(8))),
                setattr(exp_box, 'height', max(dp(50), ts[1] + dp(12))),
            ),
        )
        exp_box.add_widget(bulb)
        exp_box.add_widget(exp_lbl)

        body_col.add_widget(title_lbl)
        body_col.add_widget(exp_box)
        body_scroll.add_widget(body_col)

        close_btn = CandyButton(
            caption="Got It!",
            face_color=palette.BLUE,
            size_hint=(None, None),
            size=(dp(180), dp(46)),
            min_height=dp(44),
            grow=True,
            font_size=sp(15),
            pos_hint={'center_x': 0.5}
        )
        close_btn.bind(on_release=lambda x: self.dismiss())

        self.box.add_widget(body_scroll)
        self.box.add_widget(close_btn)
        self.add_widget(self.box)
        apply_current_font_scale(self)


class DropZone(Card):
    def __init__(self, title, color, icon_emoji='🛡️', **kwargs):
        kwargs.setdefault('orientation', 'vertical')
        kwargs.setdefault('padding', dp(14))
        kwargs.setdefault('spacing', dp(8))
        kwargs.setdefault('size_hint', (0.32, 1))
        kwargs.setdefault('bg_color', color)
        kwargs.setdefault('elevation', dp(8))
        super().__init__(**kwargs)
        self.is_good = False
        self.base_color = color

        header_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(52), spacing=dp(8))
        icon = SmartImage(
            icon=icon_emoji,
            size_hint=(None, None),
            size=(dp(38), dp(38)),
            pos_hint={'center_y': 0.5},
            voice_text=title,
        )
        label = Label(
            text=title,
            font_name=DISPLAY_FONT,
            font_size=sp(21),
            bold=True,
            color=palette.WHITE,
            halign='left',
            valign='middle'
        )
        label.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w, 1), None)),
            texture_size=lambda s, ts: setattr(header_box, 'height', max(dp(48), ts[1] + dp(10))),
        )
        header_box.add_widget(icon)
        header_box.add_widget(label)
        self.add_widget(header_box)

        self.items_list = BoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None, height=0)
        self.items_list.bind(minimum_height=self.items_list.setter('height'))
        self.items_scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.items_scroll.add_widget(self.items_list)
        self.add_widget(self.items_scroll)

    def set_hover(self, hover: bool):
        if hover:
            self.elevation = dp(16)
            self.bg_color = palette.shade(self.base_color, 1.15)
        else:
            self.elevation = dp(8)
            self.bg_color = self.base_color


class SortGameScreen(Screen, GradientBackground):
    """A drag-and-drop game for sorting safety practices into zones."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_gradient(*palette.SORT_GRADIENT)
        self.sentences_data = load_toml('sort_game.toml').get('sentences', [])

        root = FloatLayout()

        main_box = BoxLayout(orientation='vertical', padding=[dp(25), dp(15), dp(25), dp(15)], spacing=dp(10))

        # Top bar with back button (padded on right to clear GlobalControlBar)
        top_bar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(50),
            spacing=dp(12),
            padding=[0, 0, dp(220), 0]
        )
        back_btn = IconButton(
            icon='⬅️',
            diameter=dp(46),
            face_color=palette.PURPLE,
            voice_text="Back to main menu",
        )
        back_btn.bind(on_release=lambda x: self.go_back_to_menu())
        
        title = TitleLabel(
            text="Sort the Safety Practices",
            font_size=sp(26),
            color=palette.WHITE,
            halign='left',
            valign='middle'
        )
        title.bind(size=title.setter('text_size'))
        top_bar.add_widget(back_btn)
        top_bar.add_widget(title)
        main_box.add_widget(top_bar)

        self.layout = BoxLayout(orientation='horizontal', spacing=dp(16), size_hint=(1, 1))

        self.good_zone = DropZone("Safe Practices", palette.GREEN, icon_emoji='✅')
        self.good_zone.is_good = True

        center = BoxLayout(orientation='vertical', size_hint=(0.36, 1), padding=[dp(8), dp(6)], spacing=dp(8))
        instructions = Label(
            text=mixed_markup("Drag each card to Safe (left) or Unsafe (right)! 👆"),
            markup=True,
            font_name=BODY_FONT,
            font_size=sp(15),
            bold=True,
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(46)
        )
        instructions.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(8), 1), None)),
            texture_size=lambda s, ts: setattr(s, 'height', max(dp(36), ts[1] + dp(6))),
        )
        self.feedback_label = Label(
            text="Tap any sorted card to learn why!",
            font_name=BODY_FONT,
            font_size=sp(14),
            bold=True,
            color=palette.YELLOW,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(32)
        )
        self.feedback_label.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(8), 1), None)),
            texture_size=lambda s, ts: setattr(s, 'height', max(dp(28), ts[1] + dp(6))),
        )
        self.sentence_container = BoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None, height=0)
        self.sentence_container.bind(minimum_height=self.sentence_container.setter('height'))
        self.sentence_scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.sentence_scroll.add_widget(self.sentence_container)
        
        center.add_widget(instructions)
        center.add_widget(self.feedback_label)
        center.add_widget(self.sentence_scroll)

        self.bad_zone = DropZone("Unsafe Practices", palette.CORAL, icon_emoji='❌')
        self.bad_zone.is_good = False

        self.layout.add_widget(self.good_zone)
        self.layout.add_widget(center)
        self.layout.add_widget(self.bad_zone)
        main_box.add_widget(self.layout)

        root.add_widget(main_box)

        # Global Control Bar added last so it stays above all content
        self.control_bar = GlobalControlBar(
            pos_hint={'right': 0.98, 'top': 0.98}
        )
        root.add_widget(self.control_bar)
        self.add_widget(root)

        self.dragging_widget = None
        self.drag_offset = (0, 0)
        self.count = 0

    def go_back_to_menu(self):
        audio_mgr.play_sfx('click')
        self.manager.current = 'menu'

    def on_enter(self):
        self.reset_game()

    def reset_game(self):
        self.good_zone.items_list.clear_widgets()
        self.bad_zone.items_list.clear_widgets()
        self.sentence_container.clear_widgets()
        self.feedback_label.markup = False
        self.feedback_label.text = "Tap any sorted card to learn why!"
        self.feedback_label.color = palette.YELLOW
        
        sentences = list(self.sentences_data)
        random.shuffle(sentences)
        
        self.count = len(sentences)
        for item in sentences:
            btn = CandyButton(
                caption=item['text'],
                size_hint_y=None,
                height=dp(52),
                min_height=dp(48),
                grow=True,
                font_name=BODY_FONT,
                font_size=sp(14),
                face_color=palette.WHITE,
                color=palette.INK
            )
            btn.is_good = item['is_good']
            btn.explanation = item.get('explanation', "Always follow cyber safety best practices!")
            btn.bind(on_touch_down=self.on_sentence_touch_down)
            apply_current_font_scale(btn)
            self.sentence_container.add_widget(btn)

    def on_sentence_touch_down(self, instance, touch):
        if self.dragging_widget:
            return False
            
        if instance.collide_point(*touch.pos):
            touch_win = instance.to_window(*touch.pos)
            # Ignore cards currently scrolled outside the visible ScrollView area
            scroll_parent = self.sentence_scroll.parent
            if scroll_parent is not None:
                sx, sy = scroll_parent.to_widget(*touch_win)
                if not self.sentence_scroll.collide_point(sx, sy):
                    return False

            audio_mgr.play_sfx('click')
            punch_animation(instance)
            pos_in_window = instance.to_window(*instance.pos)
            self.drag_offset = (pos_in_window[0] - touch_win[0],
                               pos_in_window[1] - touch_win[1])

            self.dragging_widget = CandyButton(
                caption=instance.caption,
                size_hint=(None, None),
                size=instance.size,
                pos=pos_in_window,
                face_color=palette.CYAN,
                font_name=BODY_FONT,
                font_size=instance.font_size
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
            
            # Visual feedback & hover highlighting
            if self.good_zone.collide_point(*touch.pos):
                self.good_zone.set_hover(True)
                self.bad_zone.set_hover(False)
            elif self.bad_zone.collide_point(*touch.pos):
                self.bad_zone.set_hover(True)
                self.good_zone.set_hover(False)
            else:
                self.good_zone.set_hover(False)
                self.bad_zone.set_hover(False)

            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if touch.grab_current is self and self.dragging_widget:
            touch.ungrab(self)
            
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
        audio_mgr.play_sfx('correct')
        original_btn = self.dragging_widget.original_btn
        explanation = getattr(self.dragging_widget, 'explanation', "Follow online safety best practices!")
        text = self.dragging_widget.caption

        original_btn.parent.remove_widget(original_btn)

        new_btn = CandyButton(
            caption=text,
            size_hint=(1, None),
            height=dp(48),
            min_height=dp(44),
            grow=True,
            font_name=BODY_FONT,
            font_size=sp(13),
            face_color=palette.with_alpha(palette.WHITE, 0.95),
            color=palette.INK
        )
        new_btn.bind(on_release=lambda x: ItemExplanationPopup(text, explanation).open())
        apply_current_font_scale(new_btn)

        zone.items_list.add_widget(new_btn)
        punch_animation(new_btn)

        self.feedback_label.markup = True
        self.feedback_label.text = mixed_markup("⭐ Correct! Tap the card to see why.")
        self.feedback_label.color = palette.YELLOW
        self.count -= 1
        if self.count == 0:
            audio_mgr.play_sfx('win')
            Clock.schedule_once(lambda dt: self.go_to_win(), 1)

    def return_to_origin(self):
        audio_mgr.play_sfx('wrong')
        self.dragging_widget.original_btn.opacity = 1
        shake_animation(self.dragging_widget.original_btn)
        self.feedback_label.markup = False
        self.feedback_label.text = "Not quite! Try dragging it to the other side."
        self.feedback_label.color = palette.WHITE

    def go_to_win(self):
        WinPopup(self).open()
