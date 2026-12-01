"""Reusable styled widgets for CyberSafe Challenges.

These building blocks give every screen the same polished, playful look:
gradient backgrounds, soft-shadow cards, chunky "candy" buttons that press
down like real buttons, and image slots that show a friendly emoji placeholder
until the real illustration is dropped into ``assets/images``.
"""
import os

from kivy.graphics import BoxShadow, Color, Rectangle, RoundedRectangle
from kivy.graphics.texture import Texture
from kivy.metrics import dp, sp
from kivy.properties import (BooleanProperty, ListProperty, NumericProperty,
                             ObjectProperty, StringProperty)
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.relativelayout import RelativeLayout
from kivy.utils import escape_markup

import palette
from theme import BODY_FONT, DISPLAY_FONT, EMOJI_FONT
from utils import resource_path

IMAGE_DIR = resource_path('assets', 'images')


# ---------------------------------------------------------------------------
# Backgrounds
# ---------------------------------------------------------------------------
def vertical_gradient(top: tuple, bottom: tuple, steps: int = 64) -> Texture:
    """Builds a 1px wide texture that fades from ``bottom`` to ``top``."""
    texture = Texture.create(size=(1, steps), colorfmt='rgba')
    buf = bytearray()
    for i in range(steps):
        t = i / (steps - 1)
        for k in range(4):
            buf.append(int(255 * (bottom[k] * (1 - t) + top[k] * t)))
    texture.blit_buffer(bytes(buf), colorfmt='rgba', bufferfmt='ubyte')
    texture.wrap = 'clamp_to_edge'
    texture.mag_filter = 'linear'
    return texture


class GradientBackground:
    """Mixin that paints a vertical gradient behind a widget or screen."""

    def set_gradient(self, top: tuple, bottom: tuple):
        texture = vertical_gradient(top, bottom)
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self._gradient_rect = Rectangle(texture=texture)
        self.bind(pos=self._update_gradient, size=self._update_gradient)
        self._update_gradient()

    def _update_gradient(self, *_):
        # Screens are RelativeLayouts, so their canvas is already translated.
        local = isinstance(self, RelativeLayout)
        self._gradient_rect.pos = (0, 0) if local else self.pos
        self._gradient_rect.size = self.size


# ---------------------------------------------------------------------------
# Labels
# ---------------------------------------------------------------------------
class AppLabel(Label):
    """Body text label that wraps inside its box.

    ``grow=True`` makes the label grow vertically to fit its text, which is
    handy inside vertical BoxLayouts and scroll views.
    """
    grow = BooleanProperty(False)

    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', BODY_FONT)
        kwargs.setdefault('font_size', sp(18))
        kwargs.setdefault('color', palette.INK)
        kwargs.setdefault('halign', 'center')
        kwargs.setdefault('valign', 'middle')
        super().__init__(**kwargs)
        if self.grow:
            self.size_hint_y = None
        self.bind(size=self._update_text_size, grow=self._update_text_size,
                  font_size=self._update_text_size, texture_size=self._update_height)
        self._update_text_size()

    def _update_text_size(self, *_):
        if self.grow:
            self.text_size = (max(self.width, 1), None)
        else:
            self.text_size = (max(self.width, 1), max(self.height, 1))

    def _update_height(self, *_):
        if self.grow:
            self.height = self.texture_size[1] + dp(4)


class TitleLabel(Label):
    """Big playful title text with a soft drop shadow."""
    shadow_color = ListProperty([0, 0, 0, 0.22])
    shadow_offset = ListProperty([0, -dp(4)])

    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', DISPLAY_FONT)
        kwargs.setdefault('font_size', sp(48))
        kwargs.setdefault('color', palette.WHITE)
        kwargs.setdefault('halign', 'center')
        kwargs.setdefault('valign', 'middle')
        super().__init__(**kwargs)
        with self.canvas.before:
            self._shadow_color = Color(*self.shadow_color)
            self._shadow = Rectangle()
        self.bind(texture=self._update_shadow, texture_size=self._update_shadow,
                  pos=self._update_shadow, size=self._update_shadow,
                  shadow_color=self._update_shadow)
        self._update_shadow()

    def _update_shadow(self, *_):
        self._shadow_color.rgba = self.shadow_color
        self._shadow.texture = self.texture
        if self.texture is None:
            self._shadow.size = (0, 0)
            return
        tw, th = self.texture_size
        self._shadow.size = (tw, th)
        self._shadow.pos = (int(self.center_x - tw / 2) + self.shadow_offset[0],
                            int(self.center_y - th / 2) + self.shadow_offset[1])


class IconLabel(Label):
    """Label that renders color emoji icons."""
    font_scale_ignore = True

    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', EMOJI_FONT)
        kwargs.setdefault('font_size', sp(32))
        kwargs.setdefault('color', palette.WHITE)
        super().__init__(**kwargs)


def icon_markup(icon: str) -> str:
    """Wraps an emoji in a markup tag so it can sit inside normal text."""
    return f'[font={EMOJI_FONT}]{icon}[/font]' if icon else ''

# Comprehensive unicode regex matching emoji, pictographs, symbols and flags.
import re as _re
_EMOJI_RE = _re.compile(
    r'([𐀀-􏿿‍‎‏‼⁉ℹ↔-↪⌚-⏺Ⓜ▪-◾☀-⟯⤴-⤵⬅-⭕〰〽㊗㊙︎️]+)'
)


def mixed_markup(text: str) -> str:
    """Return Kivy markup where all emoji characters are wrapped in [font=CyberEmoji].

    Plain text segments are escaped with escape_markup so markup tags inside user
    strings are not misinterpreted. Use this for labels that mix body/display fonts
    with emoji characters.
    """
    if not text:
        return ''
    parts = _EMOJI_RE.split(text)
    result = []
    for i, chunk in enumerate(parts):
        if not chunk:
            continue
        if i % 2 == 1:
            result.append(icon_markup(chunk))
        else:
            result.append(escape_markup(chunk))
    return ''.join(result)



# ---------------------------------------------------------------------------
# Containers
# ---------------------------------------------------------------------------
class Card(BoxLayout):
    """Rounded panel with a soft drop shadow."""
    bg_color = ListProperty(palette.WHITE)
    radius = NumericProperty(dp(24))
    elevation = NumericProperty(dp(8))
    shadow_alpha = NumericProperty(0.18)
    voice_text = ObjectProperty(None, allownone=True)
    voice_atomic = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            self._shadow_color = Color(0, 0, 0, self.shadow_alpha)
            self._shadow = BoxShadow()
            self._bg_color = Color(*self.bg_color)
            self._bg = RoundedRectangle()
        self.bind(pos=self._redraw, size=self._redraw, bg_color=self._redraw,
                  radius=self._redraw, elevation=self._redraw,
                  shadow_alpha=self._redraw)
        self._redraw()

    def _redraw(self, *_):
        r = self.radius
        self._shadow_color.a = self.shadow_alpha if self.elevation > 0 else 0
        self._shadow.pos = self.pos
        self._shadow.size = self.size
        self._shadow.offset = (0, -self.elevation * 0.6)
        self._shadow.blur_radius = self.elevation * 3
        self._shadow.border_radius = (r, r, r, r)
        self._bg_color.rgba = self.bg_color
        self._bg.pos = self.pos
        self._bg.size = self.size
        self._bg.radius = [r]


# ---------------------------------------------------------------------------
# Buttons
# ---------------------------------------------------------------------------
class CandyButton(ButtonBehavior, Label):
    """Chunky 3D button that visibly presses down when tapped.

    Use ``caption`` for the text and optionally ``icon`` for an emoji shown
    before it. ``grow=True`` lets the button grow taller for long, wrapped text.
    """
    caption = StringProperty('')
    icon = StringProperty('')
    face_color = ListProperty(palette.BLUE)
    depth = NumericProperty(dp(6))
    radius = NumericProperty(dp(18))
    pad_x = NumericProperty(dp(18))
    pad_y = NumericProperty(dp(10))
    grow = BooleanProperty(False)
    min_height = NumericProperty(dp(56))
    gloss = BooleanProperty(True)
    voice_text = ObjectProperty(None, allownone=True)

    def __init__(self, **kwargs):
        if 'text' in kwargs:
            kwargs['caption'] = kwargs.pop('text')
        kwargs.setdefault('font_name', DISPLAY_FONT)
        kwargs.setdefault('font_size', sp(22))
        kwargs.setdefault('color', palette.WHITE)
        kwargs.setdefault('halign', 'center')
        kwargs.setdefault('valign', 'middle')
        kwargs.setdefault('markup', True)
        kwargs.setdefault('disabled_color', palette.STONE)
        super().__init__(**kwargs)

        with self.canvas.before:
            self._base_color = Color()
            self._base = RoundedRectangle()
            self._face_color = Color()
            self._face = RoundedRectangle()
            self._gloss_color = Color(1, 1, 1, 0.16)
            self._gloss = RoundedRectangle()

        self.bind(pos=self._redraw, size=self._redraw, state=self._redraw,
                  face_color=self._redraw, depth=self._redraw,
                  disabled=self._redraw, radius=self._redraw)
        self.bind(caption=self._compose, icon=self._compose)
        self.bind(width=self._update_text_size, grow=self._update_text_size,
                  font_size=self._update_text_size, pad_x=self._update_text_size,
                  texture_size=self._update_height)
        self._compose()
        self._update_text_size()
        self._redraw()

    @property
    def is_down(self) -> bool:
        return self.state == 'down' and not self.disabled

    def _compose(self, *_):
        parts = []
        if self.icon:
            parts.append(icon_markup(self.icon))
        if self.caption:
            parts.append(mixed_markup(self.caption))
        self.text = '  '.join(parts)

    def _update_text_size(self, *_):
        # Kivy Label padding is already inset inside text_size[0], so pass full width.
        self.text_size = (max(self.width, 1), None)

    def _update_height(self, *_):
        if self.grow:
            self.height = max(self.min_height, self.texture_size[1] + dp(4))

    def _redraw(self, *_):
        d = self.depth
        # Shift the text with the button face so it moves when pressed.
        if self.is_down:
            self.padding = [self.pad_x, self.pad_y + d * 0.75,
                            self.pad_x, self.pad_y + d * 0.25]
            face_y = self.y + d * 0.25
        else:
            self.padding = [self.pad_x, self.pad_y, self.pad_x, self.pad_y + d]
            face_y = self.y + d

        face = palette.MIST if self.disabled else self.face_color
        face_h = max(self.height - d, 0)
        r = min(self.radius, face_h / 2, self.width / 2)

        self._base_color.rgba = palette.shade(face, 0.72)
        self._base.pos = self.pos
        self._base.size = (self.width, face_h)
        self._base.radius = [r]

        self._face_color.rgba = palette.shade(face, 1.08) if self.is_down else face
        self._face.pos = (self.x, face_y)
        self._face.size = (self.width, face_h)
        self._face.radius = [r]

        self._gloss_color.a = 0.16 if self.gloss and not self.disabled else 0
        inset = min(r * 0.5, dp(10))
        self._gloss.pos = (self.x + inset, face_y + face_h * 0.55)
        self._gloss.size = (max(self.width - 2 * inset, 0), face_h * 0.36)
        self._gloss.radius = [min(r, face_h * 0.18)]


class IconButton(CandyButton):
    """Round candy button that only shows an emoji icon."""
    font_scale_ignore = True

    def __init__(self, **kwargs):
        size = kwargs.pop('diameter', dp(54))
        kwargs.setdefault('size_hint', (None, None))
        kwargs.setdefault('size', (size, size))
        kwargs.setdefault('font_size', sp(24))
        kwargs.setdefault('depth', dp(4))
        kwargs.setdefault('pad_x', 0)
        kwargs.setdefault('pad_y', 0)
        super().__init__(**kwargs)
        self.radius = self.width / 2
        self.bind(width=lambda *_: setattr(self, 'radius', self.width / 2))


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------
class SmartImage(FloatLayout):
    """Shows ``assets/images/<source>`` or a friendly emoji placeholder.

    Placeholders let the game look complete before final artwork exists.
    As soon as a PNG/JPG is saved at the expected path it is used instead.
    """
    source = StringProperty('')
    icon = StringProperty('🖼️')
    tile_color = ListProperty(palette.with_alpha(palette.WHITE, 0.35))
    radius = NumericProperty(dp(20))
    icon_ratio = NumericProperty(0.58)
    voice_text = ObjectProperty(None, allownone=True)
    voice_atomic = BooleanProperty(True)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            self._tile_color = Color(*self.tile_color)
            self._tile = RoundedRectangle()
        self._icon_label = None
        self._image = None
        self.bind(pos=self._redraw, size=self._redraw, tile_color=self._redraw,
                  radius=self._redraw)
        self.bind(source=self._rebuild, icon=self._rebuild)
        self._rebuild()

    @property
    def image_path(self) -> str:
        return resource_path('assets', 'images', self.source) if self.source else ''

    @property
    def has_image(self) -> bool:
        return bool(self.source) and os.path.exists(self.image_path)

    def _rebuild(self, *_):
        self.clear_widgets()
        self._image = None
        self._icon_label = None
        if self.has_image:
            self._image = Image(source=self.image_path, fit_mode='contain',
                                size_hint=(1, 1), pos_hint={'x': 0, 'y': 0})
            self.add_widget(self._image)
        else:
            self._icon_label = IconLabel(text=self.icon, size_hint=(1, 1),
                                         pos_hint={'x': 0, 'y': 0})
            self.add_widget(self._icon_label)
        self._redraw()

    def _redraw(self, *_):
        show_tile = not self.has_image
        self._tile_color.rgba = self.tile_color if show_tile else (0, 0, 0, 0)
        self._tile.pos = self.pos
        self._tile.size = self.size
        self._tile.radius = [min(self.radius, self.width / 2, self.height / 2)]
        if self._icon_label is not None:
            self._icon_label.font_size = max(min(self.width, self.height) * self.icon_ratio, 1)
