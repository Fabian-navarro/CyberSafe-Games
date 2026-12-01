"""Typography and live font scaling for CyberSafe Challenges.

Registers the bundled fonts with Kivy so every screen can refer to them by name:

* ``BODY_FONT``    - Body typeface designed for beginning readers. Used for
                     all reading text (sentences, answers, tips).
* ``DISPLAY_FONT`` - Chunky playful face used for titles and buttons.
* ``EMOJI_FONT``   - The system color emoji font, used for icons/placeholders.

If a font file is missing the app falls back to Kivy's default Roboto font so
the games keep working.
"""
import os
from kivy.core.text import LabelBase
from kivy.metrics import sp
import settings
from utils import resource_path

FONT_DIR = resource_path('assets', 'fonts')

BODY_FONT = 'CyberBody'
DISPLAY_FONT = 'CyberDisplay'
EMOJI_FONT = 'CyberEmoji'

FONT_SCALE_LABELS = {
    0.85: 'Small',
    1.0: 'Normal',
    1.2: 'Large',
    1.35: 'Extra Large',
}

_ROBOTO = 'data/fonts/Roboto-Regular.ttf'
_ROBOTO_BOLD = 'data/fonts/Roboto-Bold.ttf'

_EMOJI_CANDIDATES = [
    os.path.join(FONT_DIR, 'NotoEmoji-Regular.ttf'),
    os.path.join(FONT_DIR, 'seguiemj.ttf'),
    r'C:\Windows\Fonts\seguiemj.ttf',                       # Windows
    r'C:\Windows\Fonts\seguisym.ttf',                       # Windows Symbol
    '/System/Library/Fonts/Apple Color Emoji.ttc',          # macOS
    '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',    # Linux
]

_registered = False


def _font_path(filename: str):
    path = resource_path('assets', 'fonts', filename)
    return path if os.path.exists(path) else None


def find_emoji_font():
    """Returns the path of a color emoji font installed on this computer."""
    for candidate in _EMOJI_CANDIDATES:
        if os.path.exists(candidate):
            return candidate
    return None


def register_fonts():
    """Registers the game fonts with Kivy. Safe to call more than once."""
    global _registered
    if _registered:
        return
    _registered = True

    body = _font_path('Andika-Regular.ttf')
    body_bold = _font_path('Andika-Bold.ttf') or body
    if body:
        LabelBase.register(BODY_FONT, fn_regular=body, fn_bold=body_bold)
    else:
        LabelBase.register(BODY_FONT, fn_regular=_ROBOTO, fn_bold=_ROBOTO_BOLD)

    display = _font_path('LilitaOne-Regular.ttf')
    LabelBase.register(DISPLAY_FONT, fn_regular=display or _ROBOTO_BOLD)

    LabelBase.register(EMOJI_FONT, fn_regular=find_emoji_font() or _ROBOTO)


register_fonts()


def get_font_scale() -> float:
    """Returns the active global font scale multiplier from settings."""
    try:
        return float(settings.get_setting('font_scale', 1.0))
    except (TypeError, ValueError):
        return 1.0


def get_font_scale_label(scale=None) -> str:
    """Returns a friendly label for the given (or active) font scale."""
    value = get_font_scale() if scale is None else float(scale)
    return FONT_SCALE_LABELS.get(value, f'{int(round(value * 100))}%')


def scaled_sp(points: float) -> float:
    """Converts base point size to Kivy ``sp`` scaled by the active font scale."""
    return sp(points * get_font_scale())


def apply_font_scale_to_tree(widget, scale: float, previous_scale: float = 1.0):
    """Recursively scales font sizes across a widget tree without double-scaling.

    Traverses all screens inside a ``ScreenManager`` (even inactive ones) and
    invokes ``on_font_scale_changed(scale)`` on widgets that need to re-measure.
    """
    from kivy.uix.label import Label
    from kivy.uix.screenmanager import ScreenManager

    if widget is None or getattr(widget, 'font_scale_ignore', False):
        return

    if isinstance(widget, Label):
        if not hasattr(widget, '_base_font_size'):
            base_div = previous_scale if previous_scale else 1.0
            widget._base_font_size = widget.font_size / base_div
        widget.font_size = widget._base_font_size * scale

    visited = set()
    if isinstance(widget, ScreenManager):
        for screen in widget.screens:
            visited.add(id(screen))
            apply_font_scale_to_tree(screen, scale, previous_scale)

    for child in list(getattr(widget, 'children', [])):
        if id(child) not in visited:
            apply_font_scale_to_tree(child, scale, previous_scale)

    hook = getattr(widget, 'on_font_scale_changed', None)
    if callable(hook):
        hook(scale)


def apply_current_font_scale(widget):
    """Applies the currently active font scale to a freshly created widget subtree."""
    scale = get_font_scale()
    apply_font_scale_to_tree(widget, scale=scale, previous_scale=1.0)


class FontScaleController:
    """Keeps every screen and open popup synchronized with ``font_scale``."""

    def __init__(self):
        self._window = None
        self._applied_scale = 1.0
        settings.add_setting_listener(self._on_setting_changed)

    def attach(self, window):
        """Attaches to the Kivy Window and applies the persisted font scale."""
        self._window = window
        target = get_font_scale()
        self._apply_to_window(target, previous_scale=self._applied_scale)

    def detach(self):
        self._window = None

    def _on_setting_changed(self, key, value):
        if key == 'font_scale':
            try:
                new_scale = float(value)
            except (TypeError, ValueError):
                new_scale = 1.0
            self._apply_to_window(new_scale, previous_scale=self._applied_scale)

    def _apply_to_window(self, scale: float, previous_scale: float):
        if self._window is not None:
            for root in list(self._window.children):
                apply_font_scale_to_tree(root, scale=scale, previous_scale=previous_scale)
        self._applied_scale = scale


font_scale_mgr = FontScaleController()
