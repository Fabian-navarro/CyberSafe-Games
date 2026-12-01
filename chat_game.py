from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.properties import NumericProperty
from kivy.metrics import dp, sp
from utils import load_toml, get_emoji_font
from win_screen import WinPopup
from widgets import GradientBackground, CandyButton, TitleLabel, Card, SmartImage, IconButton, mixed_markup
from controls import GlobalControlBar
from audio import audio_mgr
from effects import punch_animation, shake_animation
import palette
from theme import BODY_FONT, DISPLAY_FONT, EMOJI_FONT, apply_current_font_scale


class TypingIndicator(BoxLayout):
    """An animated bubble showing 'Best Friend is typing . . .'"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = dp(48)
        self.padding = [0, 0, 0, dp(10)]

        self.label = Label(
            text="Best Friend is typing .",
            size_hint=(None, None),
            padding=[dp(18), dp(10)],
            color=palette.WHITE,
            valign='middle',
            halign='left',
            font_name=BODY_FONT,
            font_size=sp(15),
            italic=True
        )
        self.label.bind(texture_size=self._update_size)

        with self.label.canvas.before:
            Color(*palette.BLUE[:3], 0.85)
            self.bg_rect = RoundedRectangle(pos=self.label.pos, size=self.label.size, radius=[dp(18)])
        self.label.bind(pos=self._update_rect, size=self._update_rect)

        self.add_widget(self.label)
        self.add_widget(BoxLayout()) # Spacer

        self.dot_count = 1
        self.anim_event = Clock.schedule_interval(self._animate_dots, 0.35)
        apply_current_font_scale(self)

    def _animate_dots(self, dt):
        self.dot_count = (self.dot_count % 3) + 1
        dots = " ." * self.dot_count
        self.label.text = f"Best Friend is typing{dots}"

    def stop_anim(self):
        if hasattr(self, 'anim_event') and self.anim_event:
            self.anim_event.cancel()

    def _update_size(self, instance, value):
        instance.width = value[0] + dp(10)
        instance.height = max(value[1] + dp(6), dp(38))
        self.height = instance.height + self.padding[3]

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size


class ChatMessage(BoxLayout):
    def __init__(self, text, color, align, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.padding = [0, 0, 0, dp(12)]
        self.spacing = dp(8)
        self.raw_text = text

        if align == 'right':
            self.add_widget(BoxLayout()) # Spacer

        # Bubble container
        self.bubble = BoxLayout(
            size_hint=(None, None),
            padding=[dp(16), dp(12), dp(16), dp(12)]
        )
        self.bubble.voice_text = text
        self.bubble.voice_atomic = True

        with self.bubble.canvas.before:
            Color(*color)
            self.bg_rect = RoundedRectangle(pos=self.bubble.pos, size=self.bubble.size, radius=[dp(18)])
        self.bubble.bind(pos=self._update_rect, size=self._update_rect)

        # Content Label inside bubble
        self.label = Label(
            text=text,
            color=palette.WHITE,
            font_name=BODY_FONT,
            font_size=sp(16),
            valign='middle',
            halign='left',
            size_hint=(1, 1)
        )
        self.bubble.add_widget(self.label)

        if align == 'left':
            self.add_widget(self.bubble)
            self.add_widget(BoxLayout()) # Spacer
        else:
            self.add_widget(self.bubble)

        self.bind(width=self.remeasure)
        self.label.bind(font_size=self.remeasure)
        apply_current_font_scale(self)
        self.remeasure()

    def on_font_scale_changed(self, _scale):
        self.remeasure()

    def remeasure(self, *_):
        """Dynamically sizes the bubble to strictly contain wrapped text at any width or font size."""
        pad_x = self.bubble.padding[0] + self.bubble.padding[2]
        pad_y = self.bubble.padding[1] + self.bubble.padding[3]
        avail_w = self.width if self.width > dp(200) else max(Window.width - dp(80), dp(260))
        max_bubble_w = max(dp(180), min(avail_w * 0.78, dp(580)))
        max_inner_w = max(max_bubble_w - pad_x, dp(100))

        # Measure unwrapped width first to keep short messages compact
        self.label.text_size = (None, None)
        self.label.texture_update()
        raw_w = self.label.texture_size[0]

        inner_w = min(raw_w + dp(6), max_inner_w)
        self.label.text_size = (inner_w, None)
        self.label.texture_update()
        wrapped_h = self.label.texture_size[1]

        self.bubble.width = inner_w + pad_x
        self.bubble.height = max(wrapped_h + pad_y, dp(44))
        self.height = self.bubble.height + self.padding[3]

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size


class ResponseButton(CandyButton):
    def __init__(self, **kwargs):
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('height', dp(54))
        kwargs.setdefault('min_height', dp(54))
        kwargs.setdefault('face_color', palette.BLUE)
        kwargs.setdefault('font_name', BODY_FONT)
        kwargs.setdefault('font_size', sp(16))
        kwargs.setdefault('radius', dp(16))
        kwargs.setdefault('grow', True)
        super().__init__(**kwargs)
        self.is_wrong = False

    def set_wrong(self):
        self.is_wrong = True
        self.disabled = True
        self.face_color = palette.GREY
        shake_animation(self)


class ChatGameScreen(Screen, GradientBackground):
    stage = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_gradient(*palette.CHAT_GRADIENT)
        self.conversation = load_toml('chat_game.toml').get('conversations', [])

        root = FloatLayout()

        self.layout = BoxLayout(orientation='vertical', padding=[dp(25), dp(15), dp(25), dp(15)], spacing=dp(10))

        self.setup_header()

        self.messages_container = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(12), size_hint_y=None)
        self.messages_container.bind(minimum_height=self.messages_container.setter('height'))

        self.scroll = ScrollView(size_hint=(1, 1))
        self.scroll.add_widget(self.messages_container)

        self.setup_responses_area()

        self.layout.add_widget(self.header)
        self.layout.add_widget(self.scroll)
        self.layout.add_widget(self.responses_card)

        root.add_widget(self.layout)

        # Global Control Bar added last so it always sits above screen widgets
        self.control_bar = GlobalControlBar(
            pos_hint={'right': 0.98, 'top': 0.98}
        )
        root.add_widget(self.control_bar)
        self.add_widget(root)

    def setup_header(self):
        self.header = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(60),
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
        self.header.add_widget(back_btn)

        avatar = SmartImage(
            icon='🧒',
            size_hint=(None, None),
            size=(dp(48), dp(48)),
            voice_text="Best Friend",
        )
        self.header.add_widget(avatar)

        friend_name = Label(
            text="Best Friend — Read the chat and pick the safest reply!",
            font_name=DISPLAY_FONT,
            font_size=sp(19),
            color=palette.INK,
            halign='left',
            valign='middle'
        )
        friend_name.bind(size=friend_name.setter('text_size'))
        self.header.add_widget(friend_name)

    def go_back_to_menu(self):
        audio_mgr.play_sfx('click')
        self.manager.current = 'menu'

    def setup_responses_area(self):
        # A card container that frames the answer options cleanly like a response dock
        self.responses_card = Card(
            orientation='vertical',
            padding=[dp(18), dp(14), dp(18), dp(14)],
            spacing=dp(10),
            size_hint=(1, None),
            bg_color=(1, 1, 1, 0.95),
            elevation=dp(10),
            radius=dp(20)
        )
        self.responses_card.bind(minimum_height=self.responses_card.setter('height'))

        header_label = Label(
            text=mixed_markup("🛡️ Select the safest reply to help your friend:"),
            markup=True,
            font_name=DISPLAY_FONT,
            font_size=sp(16),
            color=palette.INK,
            size_hint_y=None,
            height=dp(28),
            halign='left',
            valign='middle'
        )
        header_label.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w, 1), None)),
            texture_size=lambda s, ts: setattr(s, 'height', max(dp(26), ts[1] + dp(4))),
        )
        self.responses_card.add_widget(header_label)

        self.responses_container = BoxLayout(
            orientation='vertical',
            spacing=dp(10),
            size_hint_y=None
        )
        self.responses_container.bind(minimum_height=self.responses_container.setter('height'))
        self.responses_card.add_widget(self.responses_container)

    def on_enter(self):
        self.reset_game()

    def reset_game(self):
        self.stage = 0
        self.messages_container.clear_widgets()
        self.responses_container.clear_widgets()
        if self.conversation:
            self.spawn_friend_message(self.conversation[0]['friend_message'])
            self.update_responses()

    def update_responses(self):
        self.responses_container.clear_widgets()
        if self.stage < len(self.conversation):
            node = self.conversation[self.stage]
            # Variety of kid-friendly bubble colors for answer options
            option_colors = [palette.BLUE, palette.PURPLE, palette.TEAL]
            for idx, resp_text in enumerate(node['responses']):
                bubble_color = option_colors[idx % len(option_colors)]
                btn = ResponseButton(
                    caption=resp_text,
                    face_color=bubble_color,
                    icon='👉'
                )
                btn.bind(on_release=lambda x, i=idx: self.handle_response(i, x))
                apply_current_font_scale(btn)
                self.responses_container.add_widget(btn)

    def handle_response(self, idx, btn):
        node = self.conversation[self.stage]
        if idx == node['correct_response_id']:
            audio_mgr.play_sfx('correct')
            punch_animation(btn)
            if hasattr(self, 'feedback_box') and self.feedback_box in self.responses_container.children:
                self.responses_container.remove_widget(self.feedback_box)
            self.spawn_player_message(node['responses'][idx])
            self.stage += 1
            if self.stage < len(self.conversation):
                self.spawn_friend_message(self.conversation[self.stage]['friend_message'])
                self.update_responses()
            else:
                self.show_completion()
        else:
            audio_mgr.play_sfx('wrong')
            btn.set_wrong()
            explanation = node.get('explanation', "That choice might be unsafe online!")
            self.show_feedback_tip(explanation)

    def show_feedback_tip(self, text):
        if hasattr(self, 'feedback_box') and self.feedback_box in self.responses_container.children:
            self.responses_container.remove_widget(self.feedback_box)

        self.feedback_box = Card(
            orientation='horizontal',
            size_hint=(1, None),
            height=dp(60),
            padding=[dp(15), dp(10)],
            spacing=dp(10),
            bg_color=palette.CORAL,
            elevation=dp(6),
            voice_text=f"Not safe! {text} Try selecting a safer reply.",
            voice_atomic=True,
        )

        bulb = SmartImage(icon='💡', size_hint=(None, None), size=(dp(36), dp(36)), pos_hint={'center_y': 0.5})
        lbl = Label(
            text=f"Not safe! {text} Try selecting a safer reply.",
            font_name=BODY_FONT,
            font_size=sp(14),
            bold=True,
            color=palette.WHITE,
            halign='left',
            valign='middle',
            size_hint_y=None,
            height=dp(40),
            pos_hint={'center_y': 0.5},
        )
        lbl.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(8), 1), None)),
            texture_size=lambda s, ts: (
                setattr(s, 'height', max(dp(36), ts[1] + dp(4))),
                setattr(self.feedback_box, 'height', max(dp(56), ts[1] + dp(24))),
            ),
        )
        
        self.feedback_box.add_widget(bulb)
        self.feedback_box.add_widget(lbl)
        apply_current_font_scale(self.feedback_box)
        self.responses_container.add_widget(self.feedback_box)
        Clock.schedule_once(lambda _dt: shake_animation(self.feedback_box), 0)

    def show_completion(self):
        self.responses_container.clear_widgets()
        audio_mgr.play_sfx('win')
        msg = Card(
            orientation='horizontal',
            size_hint=(1, None),
            height=dp(65),
            padding=[dp(15), dp(10)],
            bg_color=palette.GREEN,
            elevation=dp(6)
        )
        lbl = Label(
            text=mixed_markup("🎉 Great job! You chose the safest reply every time!"),
            markup=True,
            font_name=DISPLAY_FONT,
            font_size=sp(18),
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(44),
            pos_hint={'center_y': 0.5},
        )
        lbl.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(12), 1), None)),
            texture_size=lambda s, ts: (
                setattr(s, 'height', max(dp(40), ts[1] + dp(4))),
                setattr(msg, 'height', max(dp(60), ts[1] + dp(24))),
            ),
        )
        msg.add_widget(lbl)
        apply_current_font_scale(msg)
        self.responses_container.add_widget(msg)
        Clock.schedule_once(lambda _dt: punch_animation(msg), 0)
        Clock.schedule_once(lambda dt: self.go_to_win(), 2)

    def go_to_win(self):
        WinPopup(self).open()

    def spawn_friend_message(self, text):
        indicator = TypingIndicator()
        self.messages_container.add_widget(indicator)
        Clock.schedule_once(self._scroll_to_bottom, 0.1)

        def _reveal_msg(dt):
            indicator.stop_anim()
            if indicator in self.messages_container.children:
                self.messages_container.remove_widget(indicator)
            msg = ChatMessage(text=text, color=palette.BLUE, align='left')
            self.messages_container.add_widget(msg)
            audio_mgr.play_sfx('click')
            punch_animation(msg.bubble)
            Clock.schedule_once(self._scroll_to_bottom, 0.2)

        Clock.schedule_once(_reveal_msg, 1.2)

    def spawn_player_message(self, text):
        msg = ChatMessage(text=text, color=palette.GREEN, align='right')
        self.messages_container.add_widget(msg)
        punch_animation(msg.bubble)
        Clock.schedule_once(self._scroll_to_bottom, 0.2)

    def _scroll_to_bottom(self, dt):
        self.scroll.scroll_y = 0
