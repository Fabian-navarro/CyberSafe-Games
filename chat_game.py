from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.properties import NumericProperty
from utils import load_toml, BackgroundMixin, get_emoji_font
from win_screen import WinPopup
import palette

class TypingIndicator(BoxLayout):
    """An animated bubble showing 'Best Friend is typing . . .'"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = 45
        self.padding = [0, 0, 0, 10]

        self.label = Label(
            text="Best Friend is typing .",
            size_hint=(None, None),
            padding=[18, 10],
            color=palette.WHITE,
            valign='middle',
            halign='left',
            font_size=15,
            italic=True
        )
        self.label.bind(texture_size=self._update_size)

        with self.label.canvas.before:
            Color(*palette.BLUE[:3], 0.8)
            self.bg_rect = RoundedRectangle(pos=self.label.pos, size=self.label.size, radius=[18])
        self.label.bind(pos=self._update_rect, size=self._update_rect)

        self.add_widget(self.label)
        self.add_widget(BoxLayout()) # Spacer

        self.dot_count = 1
        self.anim_event = Clock.schedule_interval(self._animate_dots, 0.35)

    def _animate_dots(self, dt):
        self.dot_count = (self.dot_count % 3) + 1
        dots = " ." * self.dot_count
        self.label.text = f"Best Friend is typing{dots}"

    def stop_anim(self):
        if hasattr(self, 'anim_event') and self.anim_event:
            self.anim_event.cancel()

    def _update_size(self, instance, value):
        instance.width = value[0] + 30
        instance.height = value[1] + 20
        self.height = instance.height + self.padding[3]

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size

class ChatMessage(BoxLayout):
    def __init__(self, text, color, align, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.padding = [0, 0, 0, 12]

        if align == 'right':
            self.add_widget(BoxLayout()) # Spacer

        max_text_width = Window.width * 0.7 - 40
        self.bubble = Label(
            text=text,
            size_hint=(None, None),
            padding=[20, 15],
            color=palette.WHITE,
            valign='middle',
            halign='left',
            text_size=(max_text_width, None)
        )
        self.bubble.bind(texture_size=self._update_size)

        with self.bubble.canvas.before:
            Color(*color)
            self.bg_rect = RoundedRectangle(pos=self.bubble.pos, size=self.bubble.size, radius=[20])
        self.bubble.bind(pos=self._update_rect, size=self._update_rect)

        self.add_widget(self.bubble)

        if align == 'left':
            self.add_widget(BoxLayout()) # Spacer

    def _update_size(self, instance, value):
        max_bubble_width = Window.width * 0.7
        instance.width = min(max_bubble_width, value[0] + 40)
        instance.height = value[1] + 30
        self.height = instance.height + self.padding[3]

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size

class ResponseButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = palette.BUTTON_BG
        self.color = palette.WHITE
        self.size_hint_y = None
        self.height = 50
        self.padding = [15, 10]
        self.halign = 'center'
        self.valign = 'middle'
        self.is_wrong = False

        with self.canvas.before:
            self.bg_color_instr = Color(*palette.BUTTON_BG)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[12])
        self.bind(pos=self._update_rect, size=self._update_rect)
        self.bind(state=self._update_appearance)
        self.bind(width=self._update_text_size, texture_size=self._update_height)

    def _update_text_size(self, instance, value):
        self.text_size = (value - 30, None)

    def _update_height(self, instance, value):
        if value[1] > 0:
            self.height = max(50, value[1] + 20)

    def set_wrong(self):
        self.is_wrong = True
        self.disabled = True
        self.background_color = (0.15, 0.15, 0.15, 1)
        self.color = (0.5, 0.5, 0.5, 1)
        self._update_appearance(self, self.state)

    def _update_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size

    def _update_appearance(self, instance, value):
        if self.is_wrong:
            color = (0.15, 0.15, 0.15, 1)
        elif value == 'down':
            color = palette.CYAN
        else:
            color = palette.BUTTON_BG
        self.bg_color_instr.rgba = color

class ChatGameScreen(Screen, BackgroundMixin):
    stage = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        self.conversation = load_toml('chat_game.toml').get('conversations', [])

        self.layout = BoxLayout(orientation='vertical')

        self.setup_header()

        self.messages_container = BoxLayout(orientation='vertical', padding=20, spacing=15, size_hint_y=None)
        self.messages_container.bind(minimum_height=self.messages_container.setter('height'))

        self.scroll = ScrollView(size_hint=(1, 1))
        self.scroll.add_widget(self.messages_container)

        self.setup_responses_area()

        self.layout.add_widget(self.header)
        self.layout.add_widget(self.scroll)
        self.layout.add_widget(self.responses_container)

        self.add_widget(self.layout)

    def setup_header(self):
        self.header = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, padding=15, spacing=12)
        with self.header.canvas.before:
            Color(*palette.LIGHT_GREY)
            self.header_bg = Rectangle(pos=self.header.pos, size=self.header.size)
        self.header.bind(pos=self.update_header_bg, size=self.update_header_bg)

        avatar = BoxLayout(size_hint=(None, None), size=(40, 40))
        with avatar.canvas.before:
            Color(*palette.GREY)
            self.avatar_bg = RoundedRectangle(pos=avatar.pos, size=avatar.size, radius=[20])
        avatar.bind(pos=self.update_avatar_bg, size=self.update_avatar_bg)
        
        icon = Label(text="👤", font_size=24, font_name=get_emoji_font())
        avatar.add_widget(icon)

        friend_name = Label(text="Best Friend", font_size=20, color=palette.BLACK, halign='left')
        friend_name.bind(size=friend_name.setter('text_size'))

        self.header.add_widget(avatar)
        self.header.add_widget(friend_name)

    def setup_responses_area(self):
        self.responses_container = BoxLayout(orientation='vertical', padding=15, spacing=10, size_hint_y=None)
        self.responses_container.bind(minimum_height=self.responses_container.setter('height'))
        with self.responses_container.canvas.before:
            Color(*palette.LIGHT_GREY)
            self.responses_bg = Rectangle(pos=self.responses_container.pos, size=self.responses_container.size)
        self.responses_container.bind(pos=self.update_responses_bg, size=self.update_responses_bg)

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
            for idx, resp_text in enumerate(node['responses']):
                btn = ResponseButton(text=resp_text)
                btn.bind(on_release=lambda x, i=idx: self.handle_response(i, x))
                self.responses_container.add_widget(btn)

    def handle_response(self, idx, btn):
        """Processes the player's response and advances the game state."""
        node = self.conversation[self.stage]
        if idx == node['correct_response_id']:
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
            btn.set_wrong()
            explanation = node.get('explanation', "That choice might be unsafe online!")
            self.show_feedback_tip(explanation)

    def show_feedback_tip(self, text):
        if hasattr(self, 'feedback_box') and self.feedback_box in self.responses_container.children:
            self.responses_container.remove_widget(self.feedback_box)

        self.feedback_box = BoxLayout(orientation='vertical', size_hint=(1, None), height=55, padding=[12, 8])
        with self.feedback_box.canvas.before:
            Color(0.85, 0.25, 0.25, 1) # Red warning box
            self.fb_bg = RoundedRectangle(pos=self.feedback_box.pos, size=self.feedback_box.size, radius=[10])
        self.feedback_box.bind(pos=self._update_fb_rect, size=self._update_fb_rect)

        lbl = Label(
            text=f"💡 Why it's unsafe: {text}",
            font_size=14,
            bold=True,
            color=palette.WHITE,
            halign='center',
            valign='middle'
        )
        lbl.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))
        self.feedback_box.add_widget(lbl)
        self.responses_container.add_widget(self.feedback_box)

    def _update_fb_rect(self, instance, value):
        self.fb_bg.pos = instance.pos
        self.fb_bg.size = instance.size

    def show_completion(self):
        self.responses_container.clear_widgets()
        msg = Label(
            text="Congratulations you navigated the conversation Safely!",
            size_hint=(1, None),
            height=60,
            color=palette.WHITE
        )
        with msg.canvas.before:
            Color(*palette.VIBRANT_GREEN)
            self.comp_bg = RoundedRectangle(pos=msg.pos, size=msg.size, radius=[12])
        msg.bind(pos=self._update_comp_bg, size=self._update_comp_bg)
        self.responses_container.add_widget(msg)
        Clock.schedule_once(lambda dt: self.go_to_win(), 2)

    def _update_comp_bg(self, instance, value):
        self.comp_bg.pos = instance.pos
        self.comp_bg.size = instance.size

    def go_to_win(self):
        WinPopup(self).open()

    def update_header_bg(self, instance, value):
        self.header_bg.pos = instance.pos
        self.header_bg.size = instance.size

    def update_avatar_bg(self, instance, value):
        self.avatar_bg.pos = instance.pos
        self.avatar_bg.size = instance.size

    def update_responses_bg(self, instance, value):
        self.responses_bg.pos = instance.pos
        self.responses_bg.size = instance.size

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
            Clock.schedule_once(self._scroll_to_bottom, 0.2)

        Clock.schedule_once(_reveal_msg, 1.2)

    def spawn_player_message(self, text):
        msg = ChatMessage(text=text, color=palette.GREEN, align='right')
        self.messages_container.add_widget(msg)
        Clock.schedule_once(self._scroll_to_bottom, 0.2)

    def _scroll_to_bottom(self, dt):
        self.scroll.scroll_y = 0
