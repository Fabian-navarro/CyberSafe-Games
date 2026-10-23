"""Typography for CyberSafe Challenges.

Registers the bundled fonts with Kivy so every screen can refer to them by name:

* ``BODY_FONT``    - Andika, a typeface designed for beginning readers. Used for
                     all reading text (sentences, answers, tips).
* ``DISPLAY_FONT`` - Lilita One, a chunky playful face used for titles/buttons.
* ``EMOJI_FONT``   - The system color emoji font, used for icons/placeholders.

If a font file is missing the app falls back to Kivy's default Roboto font so
the games keep working.
"""
import os
from kivy.core.text import LabelBase

FONT_DIR = os.path.join('assets', 'fonts')

BODY_FONT = 'CyberBody'
DISPLAY_FONT = 'CyberDisplay'
EMOJI_FONT = 'CyberEmoji'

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
    path = os.path.join(FONT_DIR, filename)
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
