"""Dynamic Text-to-Speech (TTS) voiceover engine for CyberSafe Challenges.

Speaks hovered UI text aloud so 6th-grade students can listen to instructions,
chat messages, and vocabulary words in real time. Uses Windows SAPI (via
``win32com``) when available for low-latency interruptible speech, with safe
fallbacks for other platforms and headless environments.
"""
import os
import re
import shutil
import subprocess
import sys
import threading

import settings

# Strip Kivy markup tags such as [font=CyberEmoji], [/font], [b], [color=...].
_MARKUP_RE = re.compile(r'\[/?[a-zA-Z0-9_]+(?:=[^\]]*)?\]')

# Strip emoji, pictographs, dingbats, arrows, and variation selectors.
_EMOJI_RE = re.compile(
    r'[\U00010000-\U0010ffff'
    r'\u200d\u200e\u200f\u203c\u2049\u2139\u2194-\u21aa'
    r'\u231a-\u23fa\u24c2\u25aa-\u25fe\u2600-\u27ef'
    r'\u2934-\u2935\u2b05-\u2b55\u3030\u303d\u3297\u3299\ufe0e\ufe0f]+'
)


def clean_text_for_speech(text: str) -> str:
    """Converts Kivy label/button text into clean, natural text for TTS.

    Removes Kivy markup tags and emoji characters, unescapes Kivy markup
    entities, and normalizes line breaks and separators into natural pauses.
    Returns an empty string if no speakable alphanumeric text remains.
    """
    if not text or not isinstance(text, str):
        return ''

    cleaned = _MARKUP_RE.sub('', text)
    cleaned = cleaned.replace('&bl;', '[').replace('&br;', ']').replace('&amp;', '&')
    cleaned = _EMOJI_RE.sub(' ', cleaned)
    cleaned = re.sub(r'[\r\n]+', '. ', cleaned)
    cleaned = cleaned.replace('•', ', ').replace('—', ', ')
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    cleaned = re.sub(r'^[\s.,;:!\-]+|[\s,;:\-]+$', '', cleaned).strip()

    # Ignore strings with no letters or digits (e.g., emoji-only icons).
    if not any(ch.isalnum() for ch in cleaned):
        return ''
    return cleaned


class _SapiBackend:
    """Windows SAPI.SpVoice backend supporting instant async interruption."""

    SVS_FLAGS_ASYNC = 1
    SVS_PURGE_BEFORE_SPEAK = 2

    def __init__(self, rate: int = -1, volume: int = 95):
        import pythoncom
        import win32com.client

        self._pythoncom = pythoncom
        pythoncom.CoInitialize()
        self._voice = win32com.client.Dispatch('SAPI.SpVoice')
        self._voice.Rate = rate
        self._voice.Volume = volume
        self._select_english_voice()

    def _select_english_voice(self):
        try:
            voices = self._voice.GetVoices()
            preferred = None
            english_fallback = None
            for idx in range(voices.Count):
                v = voices.Item(idx)
                desc = (v.GetDescription() or '').lower()
                if 'english' in desc:
                    if english_fallback is None:
                        english_fallback = v
                    if 'zira' in desc:
                        preferred = v
                        break
            chosen = preferred or english_fallback
            if chosen is not None:
                self._voice.Voice = chosen
        except Exception:
            pass

    def speak(self, text: str):
        flags = self.SVS_FLAGS_ASYNC | self.SVS_PURGE_BEFORE_SPEAK
        self._voice.Speak(text, flags)

    def stop(self):
        flags = self.SVS_FLAGS_ASYNC | self.SVS_PURGE_BEFORE_SPEAK
        self._voice.Speak('', flags)

    def close(self):
        try:
            self.stop()
        except Exception:
            pass
        try:
            self._voice = None
            self._pythoncom.CoUninitialize()
        except Exception:
            pass


class _SubprocessBackend:
    """Cross-platform subprocess TTS fallback (PowerShell, macOS say, espeak)."""

    def __init__(self):
        self._proc = None
        self._mode = self._detect_mode()

    @staticmethod
    def _detect_mode():
        if sys.platform == 'win32' and shutil.which('powershell'):
            return 'powershell'
        if sys.platform == 'darwin' and shutil.which('say'):
            return 'say'
        if shutil.which('spd-say'):
            return 'spd-say'
        if shutil.which('espeak'):
            return 'espeak'
        return None

    @property
    def available(self) -> bool:
        return self._mode is not None

    def speak(self, text: str):
        self.stop()
        if not self._mode:
            return
        try:
            if self._mode == 'powershell':
                safe = text.replace("'", "''")
                script = (
                    "Add-Type -AssemblyName System.Speech; "
                    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                    "$s.Rate = -1; "
                    f"$s.Speak('{safe}')"
                )
                creationflags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
                self._proc = subprocess.Popen(
                    ['powershell', '-NoProfile', '-Command', script],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=creationflags,
                )
            elif self._mode == 'say':
                self._proc = subprocess.Popen(
                    ['say', '-r', '175', text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            elif self._mode == 'spd-say':
                self._proc = subprocess.Popen(
                    ['spd-say', '-C'],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self._proc = subprocess.Popen(
                    ['spd-say', text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            elif self._mode == 'espeak':
                self._proc = subprocess.Popen(
                    ['espeak', '-s', '155', text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
        except Exception:
            self._proc = None

    def stop(self):
        if self._proc is not None:
            try:
                if self._proc.poll() is None:
                    self._proc.terminate()
            except Exception:
                pass
            self._proc = None

    def close(self):
        self.stop()


class _NullBackend:
    """Silent no-op backend used when TTS is disabled or unavailable."""

    def speak(self, text: str):
        pass

    def stop(self):
        pass

    def close(self):
        pass


class VoiceoverManager:
    """Thread-safe singleton managing dynamic TTS speech playback."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_voiceover()
        return cls._instance

    def _init_voiceover(self):
        self._enabled = settings.get_setting('voiceover_enabled', True)
        self._lock = threading.Lock()
        self._cond = threading.Condition(self._lock)
        self._pending_cmd = None
        self._pending_text = ''
        self._seq = 0
        self._running = True
        self._worker = None

        settings.add_setting_listener(self._on_setting_changed)

    def _ensure_worker(self):
        if self._worker is None or not self._worker.is_alive():
            self._running = True
            self._worker = threading.Thread(
                target=self._worker_loop,
                name='CyberSafe-Voiceover-TTS',
                daemon=True,
            )
            self._worker.start()

    @staticmethod
    def _create_backend():
        if os.environ.get('CYBERSAFE_DISABLE_TTS') == '1':
            return _NullBackend()
        if sys.platform == 'win32':
            try:
                return _SapiBackend()
            except Exception as exc:
                print(f"SAPI voiceover unavailable, falling back: {exc}")
        sub = _SubprocessBackend()
        if sub.available:
            return sub
        return _NullBackend()

    def _worker_loop(self):
        backend = self._create_backend()
        last_seq = 0
        try:
            while True:
                with self._cond:
                    while self._running and self._seq == last_seq:
                        self._cond.wait(timeout=0.5)
                    if not self._running:
                        break
                    cmd = self._pending_cmd
                    text = self._pending_text
                    last_seq = self._seq

                try:
                    if cmd == 'speak' and text:
                        backend.speak(text)
                    elif cmd == 'stop':
                        backend.stop()
                except Exception as exc:
                    print(f"Voiceover speech error: {exc}")
        finally:
            backend.close()

    def _on_setting_changed(self, key, value):
        if key == 'voiceover_enabled':
            self._enabled = bool(value)
            if not self._enabled:
                self.stop()

    @property
    def enabled(self) -> bool:
        return self._enabled

    def speak(self, text: str, force: bool = False):
        """Speaks ``text`` aloud asynchronously, interrupting previous speech."""
        if not self._enabled and not force:
            return
        cleaned = clean_text_for_speech(text)
        if not cleaned:
            return
        self._ensure_worker()
        with self._cond:
            self._pending_cmd = 'speak'
            self._pending_text = cleaned
            self._seq += 1
            self._cond.notify()

    def stop(self):
        """Immediately interrupts any currently spoken voiceover."""
        if self._worker is None or not self._worker.is_alive():
            return
        with self._cond:
            self._pending_cmd = 'stop'
            self._pending_text = ''
            self._seq += 1
            self._cond.notify()

    def shutdown(self):
        """Stops speech and cleanly terminates the background TTS worker."""
        with self._cond:
            self._running = False
            self._pending_cmd = 'stop'
            self._seq += 1
            self._cond.notify_all()
        if self._worker is not None and self._worker.is_alive():
            self._worker.join(timeout=1.5)


voiceover_mgr = VoiceoverManager()


def hit_test_widget(widget, window_x: float, window_y: float) -> bool:
    """Tests whether window coordinates ``(window_x, window_y)`` hit ``widget``.

    Converts from window space through ``widget.parent`` so containers with
    local coordinate transforms (``RelativeLayout``, ``Screen``, ``ScrollView``)
    evaluate collision in the exact coordinate space of ``widget.pos``.
    """
    parent = getattr(widget, 'parent', None)
    if parent is not None and hasattr(parent, 'to_widget'):
        px, py = parent.to_widget(window_x, window_y)
    else:
        px, py = window_x, window_y
    return bool(widget.collide_point(px, py))


def extract_widget_speech(widget) -> str:
    """Returns clean speakable text for a widget, or '' if not speakable."""
    if getattr(widget, 'voice_ignore', False):
        return ''

    explicit = getattr(widget, 'voice_text', None)
    if explicit is not None:
        raw = explicit() if callable(explicit) else explicit
        return clean_text_for_speech(str(raw))

    from kivy.uix.label import Label

    if isinstance(widget, Label):
        caption = getattr(widget, 'caption', None)
        raw = caption if caption else getattr(widget, 'text', '')
        return clean_text_for_speech(raw)

    return ''


def _find_speakable_in_tree(widget, wx: float, wy: float):
    """Recursively locates the topmost visible speakable widget at ``(wx, wy)``."""
    from kivy.uix.screenmanager import ScreenManager
    from kivy.uix.stencilview import StencilView

    if widget is None or getattr(widget, 'opacity', 1.0) <= 0.01:
        return None, ''
    if getattr(widget, 'voice_ignore', False):
        return None, ''

    # Clip children inside ScrollViews / StencilViews to the visible viewport.
    if isinstance(widget, StencilView) and not hit_test_widget(widget, wx, wy):
        return None, ''

    # Atomic voiceover containers speak a single summary rather than tiny child labels.
    if getattr(widget, 'voice_atomic', False) and hit_test_widget(widget, wx, wy):
        text = extract_widget_speech(widget)
        if text:
            return widget, text

    if isinstance(widget, ScreenManager):
        current = widget.current_screen
        if current is not None:
            return _find_speakable_in_tree(current, wx, wy)
        return None, ''

    # Kivy stores widget.children topmost-first.
    for child in widget.children:
        found, text = _find_speakable_in_tree(child, wx, wy)
        if found is not None:
            return found, text

    if hit_test_widget(widget, wx, wy):
        text = extract_widget_speech(widget)
        if text:
            return widget, text

    return None, ''


def find_hovered_speakable(window, pos):
    """Finds the topmost speakable widget under ``pos`` in ``window``.

    Respects ``ModalView`` occlusion so hovering over popups never reads
    widgets hidden underneath the modal backdrop.
    """
    from kivy.uix.modalview import ModalView

    wx, wy = pos
    for root in window.children:
        found, text = _find_speakable_in_tree(root, wx, wy)
        if found is not None:
            return found, text
        if isinstance(root, ModalView):
            break
    return None, ''


class HoverVoiceoverController:
    """Listens to pointer movement on the Kivy Window and speaks hovered text."""

    def __init__(self, manager: VoiceoverManager = voiceover_mgr, debounce_sec: float = 0.18):
        self.manager = manager
        self.debounce_sec = debounce_sec
        self._window = None
        self._active_widget = None
        self._last_spoken_text = ''
        self._pending_event = None
        self._pending_widget = None
        self._pending_text = ''
        self._pointer_down = False

    def attach(self, window):
        """Binds hover tracking to the Kivy application Window."""
        if self._window is window:
            return
        self.detach()
        self._window = window
        window.bind(
            mouse_pos=self._on_mouse_pos,
            on_cursor_leave=self._on_cursor_leave,
            on_touch_down=self._on_touch_down,
            on_touch_up=self._on_touch_up,
        )

    def detach(self):
        """Unbinds hover tracking and cancels any scheduled speech."""
        self._cancel_pending()
        if self._window is not None:
            self._window.unbind(
                mouse_pos=self._on_mouse_pos,
                on_cursor_leave=self._on_cursor_leave,
                on_touch_down=self._on_touch_down,
                on_touch_up=self._on_touch_up,
            )
            self._window = None
        self._active_widget = None
        self._last_spoken_text = ''
        self._pointer_down = False

    def reset(self):
        """Clears hover state and cancels pending speech (e.g. on screen change)."""
        self._cancel_pending()
        self._active_widget = None
        self._last_spoken_text = ''

    def suppress_widget(self, widget, text: str = ''):
        """Marks ``widget`` as already announced so hover won't immediately repeat it."""
        self._cancel_pending()
        self._active_widget = widget
        self._last_spoken_text = clean_text_for_speech(text) if text else extract_widget_speech(widget)

    def _on_cursor_leave(self, *_):
        self.reset()

    def _on_touch_down(self, *_):
        self._pointer_down = True
        self._cancel_pending()

    def _on_touch_up(self, *_):
        self._pointer_down = False

    def _cancel_pending(self):
        if self._pending_event is not None:
            self._pending_event.cancel()
            self._pending_event = None
        self._pending_widget = None
        self._pending_text = ''

    def _on_mouse_pos(self, window, pos):
        if not self.manager.enabled or self._pointer_down:
            self._cancel_pending()
            if not self.manager.enabled:
                self._active_widget = None
            return

        widget, text = find_hovered_speakable(window, pos)
        if widget is None or not text:
            self._cancel_pending()
            self._active_widget = None
            self._last_spoken_text = ''
            return

        if widget is self._active_widget and text == self._last_spoken_text:
            return

        if widget is self._pending_widget and text == self._pending_text:
            return

        self._cancel_pending()
        self._pending_widget = widget
        self._pending_text = text

        from kivy.clock import Clock
        self._pending_event = Clock.schedule_once(self._fire_pending, self.debounce_sec)

    def _fire_pending(self, _dt):
        widget = self._pending_widget
        text = self._pending_text
        self._pending_event = None
        self._pending_widget = None
        self._pending_text = ''

        if not self.manager.enabled or self._pointer_down or widget is None or not text:
            return
        if getattr(widget, 'opacity', 1.0) <= 0.01 or widget.get_root_window() is None:
            return
        self._active_widget = widget
        self._last_spoken_text = text
        self.manager.speak(text)


hover_voiceover = HoverVoiceoverController()
