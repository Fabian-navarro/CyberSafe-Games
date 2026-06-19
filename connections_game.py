import random
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle
from kivy.clock import Clock
from utils import load_toml, BackgroundMixin, get_emoji_font
from win_screen import WinPopup
import palette

class MatchedGroup(BoxLayout, BackgroundMixin):
    def __init__(self, category_name, items_text, color, insight="", **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = 110 if insight else 90
        self.padding = [15, 8]
        self.set_background(color)

        cat_label = Label(
            text=category_name.upper(),
            font_size=16,
            bold=True,
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=0.3
        )
        cat_label.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))

        items_label = Label(
            text=items_text,
            font_size=18,
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=0.35
        )
        items_label.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))

        self.add_widget(cat_label)
        self.add_widget(items_label)

        if insight:
            insight_label = Label(
                text=insight,
                font_size=13,
                italic=True,
                color=palette.WHITE,
                halign='center',
                valign='middle',
                size_hint_y=0.35
            )
            insight_label.bind(width=lambda s, w: s.setter('text_size')(s, (w - 20, None)))
            self.add_widget(insight_label)

class ConnectionsGameScreen(Screen, BackgroundMixin):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_background(palette.BACKGROUND)
        self.config = load_toml('connections_game.toml')
        self.default_colors = [
            palette.GREEN, palette.BLUE, palette.ORANGE, palette.BABY_PINK,
            palette.PURPLE, palette.VIBRANT_GREEN, palette.YELLOW,
            palette.NORD_BLUE, palette.RED, palette.CYAN
        ]

        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        title = Label(text="Connections: Group safety items in 3s", font_size=28, color=palette.TEXT, size_hint_y=None, height=50)
        self.layout.add_widget(title)

        # Centered board layout container
        self.board = BoxLayout(
            orientation='vertical',
            spacing=15,
            size_hint=(None, None),
            width=600,
            pos_hint={'center_x': 0.5}
        )
        self.board.bind(minimum_height=self.board.setter('height'))

        self.matched_container = BoxLayout(orientation='vertical', spacing=15, size_hint_y=None)
        self.matched_container.bind(minimum_height=self.matched_container.setter('height'))

        self.grid = GridLayout(cols=3, spacing=15, size_hint=(1, None))
        self.grid.bind(minimum_height=self.grid.setter('height'))

        self.shuffle_btn = Button(
            text="🔀 Shuffle",
            font_name=get_emoji_font(),
            size_hint=(None, None),
            size=(140, 45),
            pos_hint={'center_x': 0.5},
            background_normal='',
            background_color=palette.BUTTON_BG,
            color=palette.WHITE,
            font_size=18,
            bold=True
        )
        self.shuffle_btn.bind(on_release=self.shuffle_unsolved)

        self.board.add_widget(self.matched_container)
        self.board.add_widget(self.grid)
        self.board.add_widget(self.shuffle_btn)

        self.layout.add_widget(self.board)
        self.add_widget(self.layout)

        self.selected = []
        self.matched_categories = []
        self.items = []
        self.active_categories_map = {}
        self.clickable = True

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
        self.rebuild_grid()

    def shuffle_unsolved(self, instance):
        self.selected = []
        random.shuffle(self.items)
        self.rebuild_grid()

    def handle_click(self, idx, btn):
        if not self.clickable:
            return
        if self.items[idx]['category'] in self.matched_categories:
            return

        if idx in self.selected:
            self.selected.remove(idx)
            btn.background_color = palette.LIGHT_GREY
        elif len(self.selected) < 3:
            self.selected.append(idx)
            btn.background_color = palette.GREY
            
        if len(self.selected) == 3:
            self.clickable = False
            self.check_match()

    def check_match(self):
        cats = [self.items[i]['category'] for i in self.selected]
        if cats[0] == cats[1] == cats[2]:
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
            self.rebuild_grid()
            
            if len(self.matched_categories) == 3:
                Clock.schedule_once(lambda dt: self.go_to_win(), 1)
            else:
                self.clickable = True
        else:
            # Flash red for incorrect match
            for idx in self.selected:
                for child in self.grid.children:
                    if hasattr(child, 'text') and child.text == self.items[idx]['text']:
                        child.background_color = palette.RED
                        Clock.schedule_once(lambda dt, c=child: setattr(c, 'background_color', palette.LIGHT_GREY), 0.5)
            Clock.schedule_once(lambda dt: setattr(self, 'clickable', True), 0.5)
            
        self.selected = []

    def rebuild_grid(self):
        self.grid.clear_widgets()
        for i, item in enumerate(self.items):
            if item['category'] in self.matched_categories:
                continue
            btn = Button(
                text=item['text'],
                background_normal='',
                background_color=palette.LIGHT_GREY,
                color=palette.TEXT,
                font_size=18,
                halign='center',
                valign='middle',
                size_hint_y=None,
                height=90
            )
            btn.bind(width=lambda s, w: s.setter('text_size')(s, (w - 10, None)))
            btn.bind(on_release=lambda x, idx=i: self.handle_click(idx, x))
            self.grid.add_widget(btn)

    def go_to_win(self):
        WinPopup(self).open()
