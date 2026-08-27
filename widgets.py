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
                             StringProperty)
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.relativelayout import RelativeLayout
from kivy.utils import escape_markup

import palette
from theme import BODY_FONT, DISPLAY_FONT, EMOJI_FONT

IMAGE_DIR = os.path.join('assets', 'images')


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
                  texture_size=self._update_height)
        self._update_text_size()

    def _update_text_size(self, *_):
        if self.grow:
            self.text_size = (max(self.width, 1), None)
        else:
            self.text_size = (max(self.width, 1), max(self.height, 1))

    def _update_height(self, *_):
        if self.grow:
            self.height = self.texture_size[1]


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
        self.bind(texture=self._update_shadow, pos=self._update_shadow,
                  size=self._update_shadow, shadow_color=self._update_shadow)
        self._update_shadow()

    def _update_shadow(self, *_):
        self._shadow_color.rgba = self.shadow_color
        self._shadow.texture = self.texture
        tw, th = self.texture_size
        self._shadow.size = (tw, th)
        self._shadow.pos = (int(self.center_x - tw / 2) + self.shadow_offset[0],
                            int(self.center_y - th / 2) + self.shadow_offset[1])


class IconLabel(Label):
    """Label that renders color emoji icons."""

    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', EMOJI_FONT)
        kwargs.setdefault('font_size', sp(32))
        kwargs.setdefault('color', palette.WHITE)
        super().__init__(**kwargs)


def icon_markup(icon: str) -> str:
    """Wraps an emoji in a markup tag so it can sit inside normal text."""
    return f'[font={EMOJI_FONT}]{icon}[/font]' if icon else ''


# ---------------------------------------------------------------------------
# Containers
# ---------------------------------------------------------------------------
class Card(BoxLayout):
    """Rounded panel with a soft drop shadow."""
    bg_color = ListProperty(palette.WHITE)
    radius = NumericProperty(dp(24))
    elevation = NumericProperty(dp(8))
    shadow_alpha = NumericProperty(0.18)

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
