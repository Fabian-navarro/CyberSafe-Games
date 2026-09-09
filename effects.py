"""Animation helpers for CyberSafe Challenges.

Includes:
- Button press bounce and punch animations
- Shaking animation for incorrect answers
"""
import random
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle, Ellipse
from kivy.uix.widget import Widget
from kivy.clock import Clock
import palette


def punch_animation(widget, scale=1.1, duration=0.15):
    """Gives a playful pop/bounce to a widget when tapped."""
    orig_w, orig_h = widget.size
    orig_x, orig_y = widget.pos
    
    target_w = orig_w * scale
    target_h = orig_h * scale
    diff_x = (target_w - orig_w) / 2
    diff_y = (target_h - orig_h) / 2
    
    anim1 = Animation(
        size=(target_w, target_h),
        pos=(orig_x - diff_x, orig_y - diff_y),
        duration=duration * 0.5,
        t='out_quad'
    )
    anim2 = Animation(
        size=(orig_w, orig_h),
        pos=(orig_x, orig_y),
        duration=duration * 0.5,
        t='in_quad'
    )
    anim = anim1 + anim2
    anim.start(widget)


def shake_animation(widget, offset=15, duration=0.06, repetitions=3):
    """Shakes a widget horizontally to visually indicate a wrong answer."""
    orig_x = widget.x
    anim = Animation(x=orig_x - offset, duration=duration)
    for _ in range(repetitions):
        anim += Animation(x=orig_x + offset, duration=duration)
        anim += Animation(x=orig_x - offset, duration=duration)
    anim += Animation(x=orig_x, duration=duration)
    anim.start(widget)
