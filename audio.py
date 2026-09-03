"""Audio manager for CyberSafe Challenges.

Provides playback for:
- Sound effects (SFX): click, correct, wrong, fanfare/win
- Background music (BGM) with looping and global mute control
- Pronunciation clips with fallback generator/placeholders
"""
import os
import math
import struct
import wave
from kivy.core.audio import SoundLoader
import settings

AUDIO_DIR = os.path.join('assets', 'audio')
SFX_DIR = os.path.join(AUDIO_DIR, 'sfx')
VOICE_DIR = os.path.join(AUDIO_DIR, 'voice')
MUSIC_DIR = os.path.join(AUDIO_DIR, 'music')

for d in [SFX_DIR, VOICE_DIR, MUSIC_DIR]:
    os.makedirs(d, exist_ok=True)


def generate_beep_wav(filepath: str, freq: float = 440.0, duration: float = 0.2, volume: float = 0.5):
    """Generates a pleasant procedural sine wave tone as an audio placeholder."""
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    with wave.open(filepath, 'w') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        
        frames = bytearray()
        for i in range(n_samples):
            t = float(i) / sample_rate
            # Smooth envelope attack and decay to avoid clicking
            envelope = min(1.0, 10.0 * (1.0 - float(i) / n_samples), 20.0 * float(i) / n_samples)
            sample_val = int(volume * envelope * 32767.0 * math.sin(2.0 * math.pi * freq * t))
            frames.extend(struct.pack('<h', max(-32768, min(32767, sample_val))))
        wav_file.writeframes(frames)


class AudioManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AudioManager, cls).__new__(cls)
            cls._instance._init_audio()
        return cls._instance

    def _init_audio(self):
        self._sounds = {}
        self._bgm = None
        self._is_music_muted = not settings.get_setting('music_enabled', True)
        self._is_sfx_muted = not settings.get_setting('sfx_enabled', True)
        
        # Listen for setting changes
        settings.add_setting_listener(self._on_setting_changed)
        
        # Prepare standard placeholder sounds
        self._ensure_placeholders()

    def _ensure_placeholders(self):
        placeholders = {
            'click': (os.path.join(SFX_DIR, 'click.wav'), 600.0, 0.08, 0.4),
            'correct': (os.path.join(SFX_DIR, 'correct.wav'), 880.0, 0.25, 0.5),
            'wrong': (os.path.join(SFX_DIR, 'wrong.wav'), 260.0, 0.3, 0.5),
            'win': (os.path.join(SFX_DIR, 'win.wav'), 1046.5, 0.6, 0.6),
            'bgm': (os.path.join(MUSIC_DIR, 'background_loop.wav'), 523.25, 2.0, 0.25),
        }
        for name, (path, freq, dur, vol) in placeholders.items():
            if not os.path.exists(path):
                try:
                    generate_beep_wav(path, freq, dur, vol)
                except Exception as e:
                    print(f"Could not generate placeholder {name}: {e}")

    def _on_setting_changed(self, key, value):
        if key == 'music_enabled':
            self._is_music_muted = not value
            if self._bgm:
                if self._is_music_muted:
                    self._bgm.stop()
                else:
                    self.play_music()
        elif key == 'sfx_enabled':
            self._is_sfx_muted = not value

    def play_sfx(self, sound_name: str):
        if self._is_sfx_muted:
            return
        
        sound_path = os.path.join(SFX_DIR, f"{sound_name}.wav")
        if not os.path.exists(sound_path):
            sound_path = os.path.join(SFX_DIR, f"{sound_name}.mp3")
        
        if not os.path.exists(sound_path):
            # Generate fallback if standard
            if sound_name in ['click', 'correct', 'wrong', 'win']:
                self._ensure_placeholders()
        
        if os.path.exists(sound_path):
            sound = self._sounds.get(sound_path)
            if not sound:
                sound = SoundLoader.load(sound_path)
                if sound:
                    self._sounds[sound_path] = sound
            if sound:
                sound.volume = settings.get_setting('sfx_volume', 0.8)
                sound.play()

    def play_music(self):
        if self._is_music_muted:
            return
        
        bgm_path = os.path.join(MUSIC_DIR, 'background_loop.wav')
        if not os.path.exists(bgm_path):
            bgm_path = os.path.join(MUSIC_DIR, 'background_loop.mp3')
        
        if os.path.exists(bgm_path):
            if not self._bgm:
                self._bgm = SoundLoader.load(bgm_path)
                if self._bgm:
                    self._bgm.loop = True
            if self._bgm:
                self._bgm.volume = settings.get_setting('music_volume', 0.5)
                self._bgm.play()

    def stop_music(self):
        if self._bgm:
            self._bgm.stop()

    def play_pronunciation(self, phrase_id: str):
        """Plays the spoken English pronunciation for a phrase or word."""
        if self._is_sfx_muted:
            return
        
        # Clean ID
        clean_id = "".join([c if c.isalnum() else "_" for c in phrase_id.lower()])[:32]
        voice_path = os.path.join(VOICE_DIR, f"{clean_id}.wav")
        
        if not os.path.exists(voice_path):
            # Create a procedural friendly pronunciation placeholder beep
            generate_beep_wav(voice_path, freq=700.0, duration=0.35, volume=0.5)
        
        sound = SoundLoader.load(voice_path)
        if sound:
            sound.volume = 1.0
            sound.play()


audio_mgr = AudioManager()
