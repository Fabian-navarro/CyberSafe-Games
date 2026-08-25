"""Color palette for CyberSafe Challenges.

Bright, high-contrast colors chosen for a playful children's game. Every color
is an RGBA tuple in the 0-1 range so it can be passed straight to Kivy.
"""


def hex_color(value: str, alpha: float = 1.0) -> tuple:
    """Converts a hex string such as '#3D8BFF' into an RGBA tuple."""
    value = value.lstrip('#')
    r, g, b = (int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (r, g, b, alpha)


def shade(color: tuple, factor: float) -> tuple:
    """Darkens (factor < 1) or lightens (factor > 1) a color, keeping alpha."""
    r, g, b, a = color
    if factor < 1:
        return (r * factor, g * factor, b * factor, a)
    mix = min(factor - 1, 1)
    return (r + (1 - r) * mix, g + (1 - g) * mix, b + (1 - b) * mix, a)


def with_alpha(color: tuple, alpha: float) -> tuple:
    """Returns the same color with a different alpha value."""
    return (color[0], color[1], color[2], alpha)


# --- Core brand colors -------------------------------------------------------
INK = hex_color('#2B2D42')          # Main text color
INK_SOFT = hex_color('#5C607A')     # Secondary text
WHITE = (1.0, 1.0, 1.0, 1.0)
BLACK = (0.0, 0.0, 0.0, 1.0)
CLOUD = hex_color('#F5F8FF')        # Light surfaces
MIST = hex_color('#E6EAF5')         # Disabled / neutral surfaces
STONE = hex_color('#9AA0B4')        # Neutral mid grey

BLUE = hex_color('#3D8BFF')
SKY = hex_color('#5CC8FF')
PURPLE = hex_color('#8B5CF6')
PINK = hex_color('#FF5FA2')
CORAL = hex_color('#FF5A5F')
ORANGE = hex_color('#FF9F1C')
AMBER = hex_color('#F59F00')
YELLOW = hex_color('#FFD23F')
GOLD = hex_color('#FFC83D')
GREEN = hex_color('#3DBE5B')
TEAL = hex_color('#14C8B0')

# --- Screen background gradients (top color, bottom color) -----------------------
MENU_GRADIENT = (hex_color('#7B61FF'), hex_color('#38C6F4'))
CHAT_GRADIENT = (hex_color('#DDEEFF'), hex_color('#F1E6FF'))
CONNECTIONS_GRADIENT = (hex_color('#FF9A5A'), hex_color('#FF5FA2'))
SORT_GRADIENT = (hex_color('#2BD4B4'), hex_color('#3D8BFF'))
ABOUT_GRADIENT = (hex_color('#8B5CF6'), hex_color('#FF5FA2'))

# Colors that keep white text readable, used for matched groups and highlights
CATEGORY_COLORS = [GREEN, BLUE, ORANGE, PINK, PURPLE, TEAL, CORAL, AMBER]

# --- Legacy names kept for compatibility with existing screens -------------------
BUTTON_BG = BLUE
BUTTON_DOWN = SKY
CYAN = SKY
GREY = STONE
LIGHT_GREY = MIST
VIBRANT_GREEN = shade(GREEN, 1.08)
BACKGROUND = CLOUD
TEXT = INK
BABY_PINK = PINK
NORD_BLUE = hex_color('#5B7DB1')
RED = CORAL

PADDING = 40
SPACING = 20
BTN_HEIGHT = 65
