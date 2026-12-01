import random
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle
from kivy.clock import Clock
from kivy.metrics import dp, sp
from utils import load_toml, get_emoji_font
from win_screen import WinPopup
from widgets import GradientBackground, CandyButton, TitleLabel, Card, SmartImage, IconButton, mixed_markup
from connections_guide import ConnectionsHowToDiagram
from controls import GlobalControlBar
from audio import audio_mgr
from effects import punch_animation, shake_animation
import palette
from theme import DISPLAY_FONT, BODY_FONT, EMOJI_FONT, apply_current_font_scale


class MatchedGroup(Card):
    def __init__(self, category_name, items_text, color, insight="", **kwargs):
        kwargs.setdefault('orientation', 'vertical')
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('padding', [dp(14), dp(8)])
        kwargs.setdefault('spacing', dp(4))
        kwargs.setdefault('bg_color', color)
        kwargs.setdefault('elevation', dp(4))
        super().__init__(**kwargs)
        self.bind(minimum_height=self.setter('height'))
        self.voice_text = f"{category_name}: {items_text}. {insight}" if insight else f"{category_name}: {items_text}"

        cat_label = Label(
            text=mixed_markup(f"✅ {category_name.upper()}"),
            markup=True,
            font_name=DISPLAY_FONT,
            font_size=sp(16),
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(24),
        )
        cat_label.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(12), 1), None)),
            texture_size=lambda s, ts: setattr(s, 'height', max(dp(22), ts[1] + dp(2))),
        )

        items_label = Label(
            text=items_text,
            font_name=BODY_FONT,
            font_size=sp(16),
            bold=True,
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(24),
        )
        items_label.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(12), 1), None)),
            texture_size=lambda s, ts: setattr(s, 'height', max(dp(22), ts[1] + dp(2))),
        )

        self.add_widget(cat_label)
        self.add_widget(items_label)

        if insight:
            insight_label = Label(
                text=insight,
                font_name=BODY_FONT,
                font_size=sp(13),
                italic=True,
                color=palette.WHITE,
                halign='center',
                valign='middle',
                size_hint_y=None,
                height=dp(20),
            )
            insight_label.bind(
                width=lambda s, w: setattr(s, 'text_size', (max(w - dp(12), 1), None)),
                texture_size=lambda s, ts: setattr(s, 'height', max(dp(18), ts[1] + dp(2))),
            )
            self.add_widget(insight_label)

        apply_current_font_scale(self)


class ConnectionsGameScreen(Screen, GradientBackground):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_gradient(*palette.CONNECTIONS_GRADIENT)
        self.config = load_toml('connections_game.toml')
        self.default_colors = palette.CATEGORY_COLORS

        root = FloatLayout()

        self.layout = BoxLayout(orientation='vertical', padding=[dp(28), dp(12), dp(28), dp(12)], spacing=dp(10))
        
        # Header with back button (padded on right to clear GlobalControlBar)
        header = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48),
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
            text="Connections Puzzle",
            font_size=sp(28),
            color=palette.WHITE,
            halign='left',
            valign='middle'
        )
        title.bind(size=title.setter('text_size'))
        header.add_widget(back_btn)
        header.add_widget(title)
        self.layout.add_widget(header)

        # How-to-play visual diagram / image placeholder above the playing board
        self.howto_diagram = ConnectionsHowToDiagram(
            size_hint=(None, None),
            width=dp(760),
            height=dp(116),
            pos_hint={'center_x': 0.5}
        )
        self.layout.bind(width=self._update_diagram_width)
        self.layout.add_widget(self.howto_diagram)

        # Direct dynamic selection prompt
        self.status_label = Label(
            text="Select 3 words that belong to the same safety topic! (0 of 3 selected)",
            markup=True,
            font_name=BODY_FONT,
            font_size=sp(15),
            bold=True,
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(26)
        )
        self.status_label.bind(
            width=lambda s, w: setattr(s, 'text_size', (max(w - dp(16), 1), None)),
            texture_size=lambda s, ts: setattr(s, 'height', max(dp(26), ts[1] + dp(4))),
        )
        self.layout.add_widget(self.status_label)

        # Centered board layout inside a ScrollView so tall font scales never clip
        self.board = BoxLayout(
            orientation='vertical',
            spacing=dp(10),
            padding=[0, dp(2), 0, dp(10)],
            size_hint=(None, None),
            width=dp(660),
            pos_hint={'center_x': 0.5}
        )
        self.board.bind(minimum_height=self.board.setter('height'))

        self.matched_container = BoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None, height=0)
        self.matched_container.bind(minimum_height=self.matched_container.setter('height'))

        self.grid = GridLayout(cols=3, spacing=dp(10), size_hint=(1, None), height=0)
        self.grid.bind(minimum_height=self.grid.setter('height'))

        self.shuffle_btn = CandyButton(
            caption="🔀 Shuffle Words",
            size_hint=(None, None),
            size=(dp(240), dp(46)),
            min_height=dp(46),
            grow=True,
            pos_hint={'center_x': 0.5},
            face_color=palette.PURPLE,
            font_size=sp(17)
        )
        self.shuffle_btn.bind(on_release=self.shuffle_unsolved)

        self.board.add_widget(self.matched_container)
        self.board.add_widget(self.grid)
        self.board.add_widget(self.shuffle_btn)

        board_wrap = BoxLayout(orientation='vertical', size_hint=(1, None))
        board_wrap.bind(minimum_height=board_wrap.setter('height'))
        board_wrap.add_widget(self.board)

        self.board_scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.board_scroll.add_widget(board_wrap)
        self.layout.add_widget(self.board_scroll)
        root.add_widget(self.layout)

        # Global Control Bar added last so it stays above all content
        self.control_bar = GlobalControlBar(
            pos_hint={'right': 0.98, 'top': 0.98}
        )
        root.add_widget(self.control_bar)
        self.add_widget(root)

        self.selected = []
        self.matched_categories = []
        self.items = []
        self.active_categories_map = {}
        self.clickable = True

    def _update_diagram_width(self, instance, width):
        self.howto_diagram.width = max(dp(420), min(width - dp(56), dp(760)))
        self.board.width = max(dp(420), min(width - dp(56), dp(660)))

    def _update_selection_prompt(self):
        count = len(self.selected)
        if count == 0:
            self.status_label.text = "Select 3 words that belong to the same safety topic! (0 of 3 selected)"
        elif count == 1:
            self.status_label.text = "Pick 2 more words from the same topic! (1 of 3 selected)"
        elif count == 2:
            self.status_label.text = "Pick 1 more word to complete your group! (2 of 3 selected)"
        else:
            self.status_label.text = "Checking your 3 words..."
        self.status_label.color = palette.WHITE

    def go_back_to_menu(self):
        audio_mgr.play_sfx('click')
        self.manager.current = 'menu'

    def on_enter(self):
        self.clickable = True
        self.reset_game()

    def reset_game(self):
        self.selected = []
        self.matched_categories = []
        self.grid.clear_widgets()
        self.matched_container.clear_widgets()
        self.items = []
        self.active_categories_map = {}
        
        all_categories = self.config.get('categories', [])
        num_categories = min(3, len(all_categories))
        active_categories = random.sample(all_categories, num_categories) if all_categories else []
        
        for cat_idx, cat in enumerate(active_categories):
            self.active_categories_map[cat_idx] = cat
            for item_text in cat['items']:
                self.items.append({'text': item_text, 'category': cat_idx, 'cat_name': cat['name']})

        random.shuffle(self.items)
        self._update_selection_prompt()
        self.rebuild_grid()

    def shuffle_unsolved(self, instance):
        audio_mgr.play_sfx('click')
        punch_animation(self.shuffle_btn)
        self.selected = []
        random.shuffle(self.items)
        self._update_selection_prompt()
        self.rebuild_grid()

    def handle_click(self, idx, btn):
        if not self.clickable:
            return
        if self.items[idx]['category'] in self.matched_categories:
            return

        audio_mgr.play_sfx('click')
        punch_animation(btn)

        if idx in self.selected:
            self.selected.remove(idx)
            btn.face_color = palette.WHITE
            btn.color = palette.INK
        elif len(self.selected) < 3:
            self.selected.append(idx)
            btn.face_color = palette.BLUE
            btn.color = palette.WHITE

        self._update_selection_prompt()

        if len(self.selected) == 3:
            self.clickable = False
            self.check_match()

    def check_match(self):
        cats = [self.items[i]['category'] for i in self.selected]
        if cats[0] == cats[1] == cats[2]:
            audio_mgr.play_sfx('correct')
            matched_cat = cats[0]
            self.matched_categories.append(matched_cat)
            
            matched_items_text = ", ".join([self.items[i]['text'] for i in self.selected])
            cat_obj = self.active_categories_map.get(matched_cat, {})
            insight_text = cat_obj.get('insight', '')
            
            group = MatchedGroup(
                category_name=self.items[self.selected[0]]['cat_name'],
                items_text=matched_items_text,
                color=self.default_colors[matched_cat % len(self.default_colors)],
                insight=insight_text
            )
            self.matched_container.add_widget(group)
            punch_animation(group)
            self.rebuild_grid()
            
            if len(self.matched_categories) == 3:
                self.status_label.text = mixed_markup("⭐ Awesome! You matched all 3 safety groups!")
                self.status_label.color = palette.YELLOW
                audio_mgr.play_sfx('win')
                Clock.schedule_once(lambda dt: self.go_to_win(), 1)
            else:
                remaining = 3 - len(self.matched_categories)
                self.status_label.text = mixed_markup(f"⭐ Great match! Find {remaining} more group(s) of 3.")
                self.status_label.color = palette.YELLOW
                self.clickable = True
        else:
            audio_mgr.play_sfx('wrong')
            shake_animation(self.grid)
            self.status_label.text = "Not a match! Try 3 words from the same safety topic."
            self.status_label.color = palette.YELLOW
            for idx in self.selected:
                for child in self.grid.children:
                    if hasattr(child, 'caption') and child.caption == self.items[idx]['text']:
                        child.face_color = palette.CORAL
                        child.color = palette.WHITE
                        Clock.schedule_once(lambda dt, c=child: setattr(c, 'face_color', palette.WHITE), 0.5)
                        Clock.schedule_once(lambda dt, c=child: setattr(c, 'color', palette.INK), 0.5)
            Clock.schedule_once(lambda dt: setattr(self, 'clickable', True), 0.5)
            
        self.selected = []

    def rebuild_grid(self):
        self.grid.clear_widgets()
        for i, item in enumerate(self.items):
            if item['category'] in self.matched_categories:
                continue
            btn = CandyButton(
                caption=item['text'],
                face_color=palette.WHITE,
                color=palette.INK,
                font_name=DISPLAY_FONT,
                font_size=sp(18),
                size_hint_y=None,
                height=dp(66),
                min_height=dp(66),
                grow=True,
            )
            btn.bind(on_release=lambda x, idx=i: self.handle_click(idx, x))
            apply_current_font_scale(btn)
            self.grid.add_widget(btn)

    def go_to_win(self):
        WinPopup(self).open()
