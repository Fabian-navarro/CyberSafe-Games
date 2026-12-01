# Automated Test Script for CyberSafe Games
# Verifies game configs, resource path resolution, TTS voiceover sanitization,
# persistent voiceover settings, live font scaling, Connections how-to diagram,
# chat bubble containment, and hover lookup.

import json
import os
import tempfile

os.environ['CYBERSAFE_DISABLE_TTS'] = '1'

from utils import load_toml, resolve_toml_path, resource_path
import utils
import settings
import theme
from voiceover import (
    clean_text_for_speech,
    extract_widget_speech,
    find_hovered_speakable,
)


def test_toml_loading_and_resource_paths():
    print("Testing TOML loading and resource path resolution...")
    for fn in ('chat_game.toml', 'connections_game.toml', 'sort_game.toml'):
        assert os.path.exists(resolve_toml_path(fn)), f"Missing {fn}"

    chat_data = load_toml('chat_game.toml')
    assert 'conversations' in chat_data
    print("Chat Game TOML loaded successfully.")

    conn_data = load_toml('connections_game.toml')
    assert 'categories' in conn_data
    print("Connections Game TOML loaded successfully.")

    sort_data = load_toml('sort_game.toml')
    assert 'sentences' in sort_data
    print("Sort Game TOML loaded successfully.")

    assert os.path.exists(resource_path('assets', 'audio', 'sfx', 'click.wav'))
    assert os.path.exists(resource_path('assets', 'audio', 'music', 'background_loop.wav'))
    print("Resource paths verified.")


def test_toml_fallback_when_missing_or_invalid():
    print("Testing built-in TOML fallback when files are missing or malformed...")
    orig_app_dir = utils.app_dir
    orig_bundle_dir = utils.bundle_dir
    try:
        with tempfile.TemporaryDirectory() as empty_dir:
            utils.app_dir = lambda: empty_dir
            utils.bundle_dir = lambda: empty_dir

            # 1. Missing .toml files fall back to built-in project content
            chat_fb = load_toml('chat_game.toml')
            conn_fb = load_toml('connections_game.toml')
            sort_fb = load_toml('sort_game.toml')
            assert len(chat_fb.get('conversations', [])) >= 5
            assert len(conn_fb.get('categories', [])) >= 5
            assert len(sort_fb.get('sentences', [])) >= 5

            # 2. Valid external .toml beside the executable overrides built-in defaults
            custom_sort = os.path.join(empty_dir, 'sort_game.toml')
            with open(custom_sort, 'w', encoding='utf-8') as f:
                f.write('[[sentences]]\ntext = "Custom classroom card"\nis_good = true\nexplanation = "Custom"\n')
            overridden = load_toml('sort_game.toml')
            assert len(overridden['sentences']) == 1
            assert overridden['sentences'][0]['text'] == 'Custom classroom card'

            # 3. Corrupted external .toml falls back cleanly instead of crashing
            with open(custom_sort, 'w', encoding='utf-8') as f:
                f.write('[[sentences\nbroken toml == syntax')
            recovered = load_toml('sort_game.toml')
            assert len(recovered.get('sentences', [])) >= 5
    finally:
        utils.app_dir = orig_app_dir
        utils.bundle_dir = orig_bundle_dir
    print("TOML fallback checks passed.")


def test_tts_text_sanitization():
    print("Testing TTS text sanitization...")
    assert clean_text_for_speech('[font=CyberEmoji]💬[/font] Chat Safety Game') == 'Chat Safety Game'
    assert clean_text_for_speech('🛡️ Select the safest reply!') == 'Select the safest reply!'
    assert clean_text_for_speech('Line 1\nLine 2') == 'Line 1. Line 2'
    assert clean_text_for_speech('Apple &bl;1&br; &amp; Banana') == 'Apple [1] & Banana'
    assert clean_text_for_speech('➡️') == ''
    assert clean_text_for_speech('   ') == ''
    print("TTS text sanitization passed.")


def test_voiceover_settings_default_and_persistence():
    print("Testing voiceover setting defaults and persistence...")
    assert settings.DEFAULT_SETTINGS['voiceover_enabled'] is True

    orig_file = settings.SETTINGS_FILE
    orig_snapshot = dict(settings._current_settings)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            settings.SETTINGS_FILE = os.path.join(tmp, 'settings.json')
            settings._current_settings = dict(settings.DEFAULT_SETTINGS)
            assert settings.get_setting('voiceover_enabled', True) is True

            assert settings.toggle_voiceover() is False
            assert settings.get_setting('voiceover_enabled') is False

            # Reload from disk and verify muted state persisted.
            settings._current_settings = dict(settings.DEFAULT_SETTINGS)
            settings.load_settings()
            assert settings.get_setting('voiceover_enabled') is False

            assert settings.toggle_voiceover() is True
            assert settings.get_setting('voiceover_enabled') is True
    finally:
        settings.SETTINGS_FILE = orig_file
        settings._current_settings = orig_snapshot
    print("Voiceover settings persistence passed.")


def test_connections_howto_diagram_and_manifest():
    print("Testing Connections how-to diagram and image manifest...")
    with open(resource_path('assets', 'images', 'manifest.json'), 'r', encoding='utf-8') as f:
        manifest = json.load(f)
    assert manifest.get('diagrams', {}).get('connections_howto') == 'connections_howto.png'

    from connections_guide import ConnectionsHowToDiagram
    diagram = ConnectionsHowToDiagram()
    assert not diagram.has_custom_image
    assert extract_widget_speech(diagram.step1).startswith('Step 1:')
    assert extract_widget_speech(diagram.step2).startswith('Step 2:')
    assert extract_widget_speech(diagram.step3).startswith('Step 3:')
    print("Connections how-to diagram checks passed.")


def test_live_font_scaling_and_bubble_containment():
    print("Testing live font scaling and chat bubble containment...")
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.label import Label
    from widgets import IconButton
    from chat_game import ChatMessage
    import palette

    container = BoxLayout()
    lbl = Label(text='Sample text', font_size=20)
    icon_btn = IconButton(icon='🔤', font_size=24)
    container.add_widget(lbl)
    container.add_widget(icon_btn)

    theme.apply_font_scale_to_tree(container, scale=1.35, previous_scale=1.0)
    assert abs(lbl.font_size - 27.0) < 0.01
    # IconButton must ignore font scale so icon stays inside its circular frame
    assert abs(icon_btn.font_size - 24.0) < 0.01

    # Re-applying should never double-scale
    theme.apply_font_scale_to_tree(container, scale=1.0, previous_scale=1.35)
    assert abs(lbl.font_size - 20.0) < 0.01

    # ChatMessage must strictly contain wrapped text even at 1.35x scale
    long_msg = (
        "Hey! I just got a weird message from 'Admin' asking for my password "
        "and my school address. Should I send it right away?"
    )
    msg = ChatMessage(text=long_msg, color=palette.BLUE, align='left', width=800)
    theme.apply_font_scale_to_tree(msg, scale=1.35, previous_scale=1.0)
    pad_y = msg.bubble.padding[1] + msg.bubble.padding[3]
    pad_x = msg.bubble.padding[0] + msg.bubble.padding[2]
    assert msg.bubble.height >= msg.label.texture_size[1] + pad_y - 1
    assert msg.bubble.width >= msg.label.texture_size[0] + pad_x - 1
    print("Live font scaling and bubble containment passed.")


def test_hover_resolution_clipping_and_modals():
    print("Testing hover voiceover hit-testing, ScrollView clipping and ModalView occlusion...")
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.label import Label
    from kivy.uix.modalview import ModalView
    from kivy.uix.scrollview import ScrollView

    class _FakeWindow:
        def __init__(self, children):
            self.children = children

    # ScrollView clipping check
    sv = ScrollView(pos=(50, 100), size=(300, 150))
    box = BoxLayout(orientation='vertical', size_hint_y=None, height=400)
    top_lbl = Label(text='Top clipped message', size_hint_y=None, height=100)
    mid_lbl = Label(text='Middle message', size_hint_y=None, height=200)
    bot_lbl = Label(text='Bottom visible message', size_hint_y=None, height=100)
    box.add_widget(top_lbl)
    box.add_widget(mid_lbl)
    box.add_widget(bot_lbl)
    sv.add_widget(box)
    box.do_layout()
    sv.scroll_y = 0
    sv.update_from_scroll()

    win = _FakeWindow([sv])
    w, txt = find_hovered_speakable(win, (120, 130))
    assert w is bot_lbl and txt == 'Bottom visible message'

    # Outside ScrollView bounds should not hit clipped children
    w_out, txt_out = find_hovered_speakable(win, (120, 50))
    assert w_out is None and txt_out == ''

    # ModalView on top occludes background widgets
    modal = ModalView(pos=(0, 0), size=(600, 600))
    modal_lbl = Label(text='Popup title', pos=(200, 200), size=(200, 100))
    modal.add_widget(modal_lbl)
    win_with_modal = _FakeWindow([modal, sv])

    wm, txtm = find_hovered_speakable(win_with_modal, (120, 130))
    assert wm is None and txtm == ''
    wm2, txtm2 = find_hovered_speakable(win_with_modal, (250, 250))
    assert wm2 is modal_lbl and txtm2 == 'Popup title'
    print("Hover voiceover resolution checks passed.")


if __name__ == "__main__":
    test_toml_loading_and_resource_paths()
    test_toml_fallback_when_missing_or_invalid()
    test_tts_text_sanitization()
    test_voiceover_settings_default_and_persistence()
    test_connections_howto_diagram_and_manifest()
    test_live_font_scaling_and_bubble_containment()
    test_hover_resolution_clipping_and_modals()
    print("All tests passed!")
