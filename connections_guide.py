"""Visual how-to-play diagram for the Connections Puzzle.

Displays a custom illustration from ``assets/images/connections_howto.png``
if present; otherwise renders a colorful 3-step visual diagram built with
Kivy UI elements so kids immediately understand how to group 3 matching words.
"""
import os

from kivy.graphics import Color, Line, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty, ObjectProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.label import Label

import palette
from theme import BODY_FONT, DISPLAY_FONT
from utils import resource_path
from widgets import Card, mixed_markup

HOWTO_IMAGE_NAME = 'connections_howto.png'


class _MiniPill(BoxLayout):
    """Small rounded word tile used inside Step 1 of the how-to diagram."""

    def __init__(self, text: str, bg_color: tuple, **kwargs):
        kwargs.setdefault('padding', [dp(4), dp(2)])
        super().__init__(**kwargs)
        with self.canvas.before:
            self._color = Color(*bg_color)
            self._rect = RoundedRectangle(radius=[dp(8)])
        self.bind(pos=self._redraw, size=self._redraw)

        lbl = Label(
            text=text,
            font_name=BODY_FONT,
            font_size=sp(11),
            bold=True,
            color=palette.WHITE,
            halign='center',
            valign='middle',
        )
        lbl.bind(size=lbl.setter('text_size'))
        self.add_widget(lbl)

    def _redraw(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size


class _MiniGroupBadge(BoxLayout):
    """Miniature matched-category banner shown in Step 2 of the diagram."""

    def __init__(self, title: str, items: str, bg_color: tuple, **kwargs):
        kwargs.setdefault('orientation', 'vertical')
        kwargs.setdefault('padding', [dp(6), dp(3)])
        kwargs.setdefault('spacing', dp(1))
        super().__init__(**kwargs)
        with self.canvas.before:
            self._color = Color(*bg_color)
            self._rect = RoundedRectangle(radius=[dp(10)])
        self.bind(pos=self._redraw, size=self._redraw)

        title_lbl = Label(
            text=mixed_markup(title),
            markup=True,
            font_name=DISPLAY_FONT,
            font_size=sp(11),
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=0.52,
        )
        title_lbl.bind(size=title_lbl.setter('text_size'))

        items_lbl = Label(
            text=items,
            font_name=BODY_FONT,
            font_size=sp(10),
            bold=True,
            color=palette.WHITE,
            halign='center',
            valign='middle',
            size_hint_y=0.48,
        )
        items_lbl.bind(size=items_lbl.setter('text_size'))

        self.add_widget(title_lbl)
        self.add_widget(items_lbl)

    def _redraw(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size


class _MiniColorBar(BoxLayout):
    """Tiny rounded horizontal bar representing a solved group in Step 3."""

    def __init__(self, bg_color: tuple, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*bg_color)
            self._rect = RoundedRectangle(radius=[dp(4)])
        self.bind(pos=self._redraw, size=self._redraw)

    def _redraw(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size


class _StepBox(BoxLayout):
    """Softly tinted container holding one step of the how-to diagram."""
    voice_text = ObjectProperty(None, allownone=True)
    voice_atomic = BooleanProperty(True)
    font_scale_ignore = True

    def __init__(self, tint: tuple, border_color: tuple, heading: str, **kwargs):
        kwargs.setdefault('orientation', 'vertical')
        kwargs.setdefault('padding', [dp(8), dp(5)])
        kwargs.setdefault('spacing', dp(4))
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*tint)
            self._rect = RoundedRectangle(radius=[dp(12)])
            Color(*border_color)
            self._border = Line(width=dp(1.2))
        self.bind(pos=self._redraw, size=self._redraw)

        self.heading_label = Label(
            text=heading,
            font_name=BODY_FONT,
            font_size=sp(12),
            bold=True,
            color=palette.INK,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(18),
        )
        self.heading_label.bind(size=self.heading_label.setter('text_size'))
        self.add_widget(self.heading_label)

    def _redraw(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._border.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(12))


class ConnectionsHowToDiagram(Card):
    """How-to-play diagram placeholder for the Connections Puzzle.

    Automatically displays ``assets/images/connections_howto.png`` if a custom
    diagram image is provided; otherwise builds an interactive-looking 3-step
    example using UI widgets.
    """

    def __init__(self, image_source: str = HOWTO_IMAGE_NAME, **kwargs):
        kwargs.setdefault('orientation', 'vertical')
        kwargs.setdefault('size_hint', (1, None))
        kwargs.setdefault('height', dp(116))
        kwargs.setdefault('padding', [dp(14), dp(8), dp(14), dp(8)])
        kwargs.setdefault('spacing', dp(6))
        kwargs.setdefault('bg_color', (1, 1, 1, 0.94))
        kwargs.setdefault('radius', dp(18))
        kwargs.setdefault('elevation', dp(6))
        kwargs.setdefault(
            'voice_text',
            "How to play Connections: Tap 3 words that belong to the same safety topic to form a group. Find all 3 groups to win!",
        )
        super().__init__(**kwargs)

        self.image_source = image_source
        self.image_path = resource_path('assets', 'images', image_source) if image_source else ''

        if self.has_custom_image:
            self.voice_atomic = True
            self._build_custom_image()
        else:
            self._build_ui_diagram()

    @property
    def has_custom_image(self) -> bool:
        return bool(self.image_path) and os.path.exists(self.image_path)

    def _build_custom_image(self):
        img = Image(source=self.image_path, fit_mode='contain', size_hint=(1, 1))
        self.add_widget(img)

    def _build_ui_diagram(self):
        # Direct, kid-friendly how-to banner heading
        self.title_label = Label(
            text=mixed_markup("🧩 How to Play: Tap 3 words that belong to the same topic!"),
            markup=True,
            font_name=DISPLAY_FONT,
            font_size=sp(15),
            color=palette.INK,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(22),
        )
        self.title_label.bind(size=self.title_label.setter('text_size'))
        self.add_widget(self.title_label)

        flow = BoxLayout(orientation='horizontal', spacing=dp(6), size_hint=(1, 1))

        # Step 1: Example of selecting 3 related words
        self.step1 = _StepBox(
            tint=palette.with_alpha(palette.BLUE, 0.12),
            border_color=palette.with_alpha(palette.BLUE, 0.35),
            heading="1. Tap 3 related words (Example)",
            size_hint_x=0.36,
            voice_text="Step 1: Tap 3 related words, for example Apple, Banana, and Grape.",
        )
        pills_row = BoxLayout(orientation='horizontal', spacing=dp(4), size_hint=(1, 1))
        for word in ("Apple", "Banana", "Grape"):
            pills_row.add_widget(_MiniPill(word, palette.BLUE))
        self.step1.add_widget(pills_row)

        arrow1 = Label(
            text=mixed_markup("➡️"),
            markup=True,
            font_size=sp(18),
            size_hint_x=None,
            width=dp(24),
        )
        arrow1.voice_ignore = True

        # Step 2: Matched topic banner
        self.step2 = _StepBox(
            tint=palette.with_alpha(palette.GREEN, 0.14),
            border_color=palette.with_alpha(palette.GREEN, 0.4),
            heading="2. They match a topic!",
            size_hint_x=0.33,
            voice_text="Step 2: When all 3 words match, they form a topic group like Fruits!",
        )
        self.step2.add_widget(
            _MiniGroupBadge("✅ FRUITS", "Apple, Banana, Grape", palette.GREEN)
        )

        arrow2 = Label(
            text=mixed_markup("➡️"),
            markup=True,
            font_size=sp(18),
            size_hint_x=None,
            width=dp(24),
        )
        arrow2.voice_ignore = True

        # Step 3: Complete all 3 groups to win
        self.step3 = _StepBox(
            tint=palette.with_alpha(palette.ORANGE, 0.15),
            border_color=palette.with_alpha(palette.ORANGE, 0.42),
            heading="3. Match all 3 to win!",
            size_hint_x=0.31,
            voice_text="Step 3: Match all 3 safety groups to win the puzzle!",
        )
        win_row = BoxLayout(orientation='horizontal', spacing=dp(6), size_hint=(1, 1))
        bars = BoxLayout(orientation='vertical', spacing=dp(3), size_hint=(0.68, 1))
        for col in (palette.GREEN, palette.BLUE, palette.ORANGE):
            bars.add_widget(_MiniColorBar(col))
        trophy = Label(
            text=mixed_markup("🏆"),
            markup=True,
            font_size=sp(24),
            size_hint=(0.32, 1),
        )
        win_row.add_widget(bars)
        win_row.add_widget(trophy)
        self.step3.add_widget(win_row)

        flow.add_widget(self.step1)
        flow.add_widget(arrow1)
        flow.add_widget(self.step2)
        flow.add_widget(arrow2)
        flow.add_widget(self.step3)
        self.add_widget(flow)
