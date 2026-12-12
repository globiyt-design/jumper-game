# музыка и звуки

import pygame
from .resources import AUDIO_OK, load_sound
from .settings import ZONES


class Audio:
    SFX = {
        "jump": "jump.wav", "djump": "djump.wav", "spring": "spring.wav", "coin": "coin.wav",
        "gem": "gem.wav", "hit": "hit.wav", "power": "power.wav", "stomp": "stomp.wav",
        "magnet": "magnet.wav", "laser": "laser.wav", "warn": "warn.wav", "meteor": "meteor.wav",
        "rank": "rank.wav", "star": "star.wav", "heart": "heart.wav", "win": "win.wav", "gameover": "gameover.wav", "pause": "pause.wav",
    }
    TRACK_FALLBACKS = ["bg_theme.wav"]

    def __init__(self, music_level=5, sfx_level=8):
        self.muted = False
        self.sfx = {k: load_sound(v) for k, v in self.SFX.items()}
        self.tracks = {}
        for name in [z[2] for z in ZONES] + ["menu"]:
            snd = load_sound(name + ".wav")
            if snd is None:
                for fb in self.TRACK_FALLBACKS:
                    snd = load_sound(fb)
                    if snd:
                        break
            self.tracks[name] = snd
        self.channels = [pygame.mixer.Channel(0), pygame.mixer.Channel(1)] if AUDIO_OK else []
        self.cur = 0
        self.current_track = None
        self.set_levels(music_level, sfx_level)

    def play(self, name):
        snd = self.sfx.get(name)
        if snd and not self.muted:
            snd.play()

    def play_music(self, name, fade_ms=1000, volume=None):
        if not AUDIO_OK or name == self.current_track:
            return
        self.current_track = name
        old = self.channels[self.cur]
        old.fadeout(fade_ms)
        snd = self.tracks.get(name)
        if snd is None:
            return
        self.cur = 1 - self.cur
        ch = self.channels[self.cur]
        snd.set_volume(self._vol(volume))
        ch.play(snd, loops=-1, fade_ms=fade_ms)

    def stop_music(self, fade_ms=600):
        if not AUDIO_OK:
            return
        self.current_track = None
        for ch in self.channels:
            ch.fadeout(fade_ms)

    def _vol(self, volume=None):
        return 0.0 if self.muted else (self.music_volume if volume is None else volume)

    def set_music_volume(self, volume=None):
        if not AUDIO_OK:
            return
        snd = self.tracks.get(self.current_track)
        if snd:
            snd.set_volume(self._vol(volume))

    # громкость от 0 до 10
    def set_levels(self, music, sfx):
        self.music_level, self.sfx_level = music, sfx
        self.music_volume = music / 10.0 * 0.8
        for snd in self.sfx.values():
            if snd:
                snd.set_volume(sfx / 10.0)
        self.set_music_volume()

    def toggle_mute(self):
        self.muted = not self.muted
        self.set_music_volume()
