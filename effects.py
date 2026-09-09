"""Animation and visual particle effects for CyberSafe Challenges.

Includes:
- Button press bounce and punch animations
- Shaking animation for incorrect answers
- Confetti celebration bursts for victories and high scores
- Smooth element transitions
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


class ConfettiCelebration(Widget):
    """Renders vibrant celebratory confetti particles bursting across the screen."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.particles = []
        colors = [
            palette.GOLD, palette.PINK, palette.CYAN, palette.GREEN,
            palette.PURPLE, palette.ORANGE, palette.YELLOW
        ]
        
        with self.canvas:
            for _ in range(60):
                color = random.choice(colors)
                Color(*color)
                # Random shape
                size = random.uniform(8, 16)
                rect = RoundedRectangle(
                    pos=(random.uniform(0, 1000), random.uniform(0, 700)),
                    size=(size, size * random.uniform(0.5, 1.5)),
                    radius=[4]
                )
                vx = random.uniform(-4, 4)
                vy = random.uniform(4, 12)
                self.particles.append({'rect': rect, 'vx': vx, 'vy': vy, 'gravity': 0.3})
        
        self.clock_event = Clock.schedule_interval(self._update_particles, 1.0 / 60.0)

    def _update_particles(self, dt):
        for p in self.particles:
            x, y = p['rect'].pos
            p['vy'] -= p['gravity']
            p['rect'].pos = (x + p['vx'], y + p['vy'])
            if y < -50:
                p['rect'].pos = (random.uniform(0, self.width or 1000), self.height or 700)
                p['vy'] = random.uniform(4, 10)

    def stop(self):
        if hasattr(self, 'clock_event') and self.clock_event:
            self.clock_event.cancel()
