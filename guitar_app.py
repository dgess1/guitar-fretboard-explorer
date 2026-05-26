"""
Guitar Fretboard Explorer
=========================
Learn notes, find chord fingerings, and identify chords by ear.

Requirements: pip install pygame numpy
"""

import random
import re
import threading
import tkinter as tk
from tkinter import ttk

try:
    import numpy as np
    import pygame
    import pygame.sndarray
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False

NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
NOTE_ALIASES = {
    'Db': 'C#', 'Eb': 'D#', 'Fb': 'E', 'Gb': 'F#',
    'Ab': 'G#', 'Bb': 'A#', 'Cb': 'B', 'E#': 'F', 'B#': 'C',
}

STRING_PITCHES = [4, 9, 2, 7, 11, 4]
STRING_MIDI = [40, 45, 50, 55, 59, 64]
STRING_NAMES = ['E', 'A', 'D', 'G', 'B', 'e']

CHORD_INTERVALS = {
    '': [0, 4, 7], 'maj': [0, 4, 7],
    'm': [0, 3, 7],
    '5': [0, 7],
    '6': [0, 4, 7, 9], 'm6': [0, 3, 7, 9],
    '7': [0, 4, 7, 10], 'maj7': [0, 4, 7, 11],
    'm7': [0, 3, 7, 10], 'mmaj7': [0, 3, 7, 11],
    'dim': [0, 3, 6], 'dim7': [0, 3, 6, 9],
    'hdim7': [0, 3, 6, 10], 'aug': [0, 4, 8],
    'aug7': [0, 4, 8, 10], 'sus2': [0, 2, 7],
    'sus4': [0, 5, 7], '7sus4': [0, 5, 7, 10],
    'add9': [0, 4, 7, 14], '9': [0, 4, 7, 10, 14],
    'maj9': [0, 4, 7, 11, 14], 'm9': [0, 3, 7, 10, 14],
    '11': [0, 4, 7, 10, 14, 17],
    '13': [0, 4, 7, 10, 14, 17, 21],
    '6/9': [0, 4, 7, 9, 14],
}

OPEN_VOICINGS = {
    'E': [0, 2, 2, 1, 0, 0], 'Em': [0, 2, 2, 0, 0, 0],
    'E7': [0, 2, 0, 1, 0, 0], 'Em7': [0, 2, 0, 0, 0, 0],
    'Emaj7': [0, 2, 1, 1, 0, 0], 'Eaug': [0, 3, 2, 1, 1, 0],
    'Edim': [0, 1, 2, 0, -1, -1], 'Esus4': [0, 2, 2, 2, 0, 0],
    'A': [-1, 0, 2, 2, 2, 0], 'Am': [-1, 0, 2, 2, 1, 0],
    'A7': [-1, 0, 2, 0, 2, 0], 'Am7': [-1, 0, 2, 0, 1, 0],
    'Amaj7': [-1, 0, 2, 1, 2, 0], 'Aaug': [-1, 0, 3, 2, 2, 1],
    'Adim': [-1, 0, 1, 2, 1, -1], 'Asus2': [-1, 0, 2, 2, 0, 0],
    'Asus4': [-1, 0, 2, 2, 3, 0],
    'D': [-1, -1, 0, 2, 3, 2], 'Dm': [-1, -1, 0, 2, 3, 1],
    'D7': [-1, -1, 0, 2, 1, 2], 'Dm7': [-1, -1, 0, 2, 1, 1],
    'Dmaj7': [-1, -1, 0, 2, 2, 2], 'Daug': [-1, -1, 0, 3, 3, 2],
    'Ddim': [-1, -1, 0, 1, 3, 1], 'Dsus2': [-1, -1, 0, 2, 3, 0],
    'Dsus4': [-1, -1, 0, 2, 3, 3], 'Dadd9': [-1, -1, 4, 2, 3, 0],
    'G': [3, 2, 0, 0, 0, 3], 'Gm': [3, 5, 5, 3, 3, 3],
    'G7': [3, 2, 0, 0, 0, 1], 'Gm7': [3, 5, 3, 3, 3, 3],
    'Gmaj7': [3, 2, 0, 0, 0, 2], 'Gaug': [3, 2, 1, 0, 0, 3],
    'Gsus2': [3, 0, 0, 2, 3, 3], 'Gsus4': [3, 3, 0, 0, 1, 3],
    'Gadd9': [3, 2, 0, 2, 0, 3],
    'C': [-1, 3, 2, 0, 1, 0], 'Cm': [-1, 3, 5, 5, 4, 3],
    'C7': [-1, 3, 2, 3, 1, 3], 'Cm7': [-1, 3, 5, 3, 4, 3],
    'Cmaj7': [-1, 3, 2, 0, 0, 0], 'Caug': [-1, 3, 2, 1, 1, 0],
    'Csus2': [-1, 3, 5, 5, 3, 3], 'Csus4': [-1, 3, 3, 0, 1, 1],
    'Cadd9': [-1, 3, 2, 0, 3, 0],
    'F': [1, 3, 3, 2, 1, 1], 'Fm': [1, 3, 3, 1, 1, 1],
    'F7': [1, 3, 1, 2, 1, 1], 'Fm7': [1, 3, 1, 1, 1, 1],
    'Fmaj7': [-1, -1, 3, 2, 1, 0], 'Fsus2': [-1, -1, 3, 0, 1, 1],
    'B': [-1, 2, 4, 4, 4, 2], 'Bm': [-1, 2, 4, 4, 3, 2],
    'B7': [-1, 2, 1, 2, 0, 2], 'Bm7': [-1, 2, 0, 2, 0, 2],
    'Bmaj7': [-1, 2, 4, 3, 4, 2], 'Bsus2': [-1, 2, 4, 4, 2, 2],
    'Bsus4': [-1, 2, 4, 4, 5, 2],
    'Bb': [-1, 1, 3, 3, 3, 1], 'Bbm': [-1, 1, 3, 3, 2, 1],
    'Bb7': [-1, 1, 3, 1, 3, 1], 'Bbmaj7': [-1, 1, 3, 2, 3, 1],
    'Ab': [4, 6, 6, 5, 4, 4], 'Abm': [4, 6, 6, 4, 4, 4],
    'Ab7': [4, 6, 4, 5, 4, 4],
    'Eb': [-1, -1, 1, 3, 4, 3], 'Ebm': [-1, -1, 1, 3, 4, 2],
    'Db': [-1, 4, 3, 1, 2, 1], 'Dbm': [-1, 4, 6, 6, 5, 4],
    'Gb': [2, 4, 4, 3, 2, 2], 'Gbm': [2, 4, 4, 2, 2, 2],
}

E_SHAPE = {
    '': [0, 2, 2, 1, 0, 0],
    'm': [0, 2, 2, 0, 0, 0],
    '7': [0, 2, 0, 1, 0, 0],
    'm7': [0, 2, 0, 0, 0, 0],
    'maj7': [0, 2, 1, 1, 0, 0],
    'sus4': [0, 2, 2, 2, 0, 0],
}
A_SHAPE = {
    '': [-1, 0, 2, 2, 2, 0],
    'm': [-1, 0, 2, 2, 1, 0],
    '7': [-1, 0, 2, 0, 2, 0],
    'm7': [-1, 0, 2, 0, 1, 0],
    'maj7': [-1, 0, 2, 1, 2, 0],
}

SAMPLE_RATE = 44100
AUDIO_CHANNELS = 0
ACTIVE_SOUNDS = []

APP_BG = '#f5f2ea'
PANEL_BG = '#ede9df'
HEADER_BG = '#e4dfd3'
SEP_COLOR = '#ccc5b5'
TEXT_DARK = '#2c2010'
TEXT_MID = '#6b5840'
TEXT_LIGHT = '#a0907a'
ACCENT = '#7c4d1e'
ACCENT_LT = '#b07030'
BTN_BG = '#dbd5c8'
BTN_HOVER = '#ccc5b5'
GREEN_BG = '#2e7d32'
GREEN_FG = '#e8f5e9'
WOOD_DARK = '#180d03'
WOOD_EDGE = '#3e200c'
NUT_IVORY = '#f5f0dc'
NUT_SHADOW = '#c8c09a'
FRET_WIRE = '#9a8858'
FRET_SHADOW = '#0a0602'
INLAY_IVORY = '#ede8cc'
INLAY_EDGE = '#b8b090'
STRING_CLR = ['#9a6820', '#aa7828', '#ba8838', '#ceaa60', '#e0cc90', '#f0e4b8']
DOT_GOLD = '#f0bb28'
DOT_EDGE = '#b08820'
DOT_TEXT_C = '#180d03'
OPEN_CLR = '#3da85a'
MUTE_CLR = '#c83030'


def normalize_chord_name(text: str) -> str:
    text = text.strip()
    for flat, sharp in NOTE_ALIASES.items():
        text = text.replace(flat, sharp)
    return text


def parse_chord(text: str):
    text = normalize_chord_name(text)
    match = re.match(r'^([A-G][#]?)(.*)$', text)
    if not match:
        return None
    root_name, quality = match.group(1), match.group(2)
    if root_name not in NOTE_NAMES:
        return None
    quality = quality.replace('min', 'm').replace('Maj', 'maj')
    if quality == 'M':
        quality = 'maj'
    return {'root': NOTE_NAMES.index(root_name), 'root_name': root_name, 'quality': quality}


def display_quality(quality: str) -> str:
    return '' if quality in ('', 'maj') else quality


def interval_note_names(root: int, quality: str):
    intervals = CHORD_INTERVALS.get(quality)
    if intervals is None and 'min' in quality:
        intervals = CHORD_INTERVALS.get(quality.replace('min', 'm'))
    if not intervals:
        return []
    return [NOTE_NAMES[(root + interval) % 12] for interval in intervals]


def get_voicing(chord_text: str):
    chord_text = chord_text.strip()
    if chord_text in OPEN_VOICINGS:
        return OPEN_VOICINGS[chord_text]
    parsed = parse_chord(chord_text)
    if not parsed:
        return None

    root = parsed['root']
    quality = parsed['quality']

    shape_candidates = []
    if quality in E_SHAPE:
        diff = (root - 4 + 12) % 12
        shape_candidates.append([fret + diff if fret >= 0 else -1 for fret in E_SHAPE[quality]])
    if quality in A_SHAPE:
        diff = (root - 9 + 12) % 12
        shape_candidates.append([-1 if idx == 0 else (fret + diff if fret >= 0 else -1)
                                 for idx, fret in enumerate(A_SHAPE[quality])])
    if shape_candidates:
        return min(shape_candidates,
                   key=lambda v: max((f for f in v if f >= 0), default=0))

    intervals = CHORD_INTERVALS.get(quality)
    if not intervals:
        return None
    chord_notes = {(root + interval) % 12 for interval in intervals}
    frets = []
    for string_pitch in STRING_PITCHES:
        best = -1
        for fret in range(13):
            if (string_pitch + fret) % 12 in chord_notes:
                best = fret
                break
        frets.append(best)
    return frets


def note_names_for_frets(frets):
    unique = sorted({
        (STRING_PITCHES[string_index] + fret) % 12
        for string_index, fret in enumerate(frets)
        if fret >= 0
    })
    return [NOTE_NAMES[note] for note in unique]


def chord_candidates(notes):
    note_set = set(notes)
    candidates = []
    for root in note_set:
        for quality, intervals in CHORD_INTERVALS.items():
            chord_set = {(root + interval) % 12 for interval in intervals}
            if chord_set == note_set:
                label = NOTE_NAMES[root] + display_quality(quality)
                candidates.append((len(intervals), root, label))
    candidates.sort(key=lambda item: (-item[0], item[1], item[2]))
    seen = set()
    unique = []
    for _, _, label in candidates:
        if label not in seen:
            seen.add(label)
            unique.append(label)
    return unique


def identify_chord(frets):
    notes = sorted({
        (STRING_PITCHES[string_index] + fret) % 12
        for string_index, fret in enumerate(frets)
        if fret >= 0
    })
    if len(notes) < 2:
        return None

    candidates = chord_candidates(notes)
    if candidates:
        return candidates[0]

    if len(notes) == 2:
        interval = (notes[1] - notes[0]) % 12
        if interval in (5, 7):
            root = notes[0] if interval == 7 else notes[1]
            return NOTE_NAMES[root] + '5'
    return None


def karplus_strong(midi_note: int, duration: float = 2.0, brightness: float = 0.996,
                   warmth: int = 2, body_mix: float = 0.12, volume: float = 0.65):
    freq = 440.0 * (2.0 ** ((midi_note - 69) / 12.0))
    n_samples = int(SAMPLE_RATE * duration)
    period = max(2, int(round(SAMPLE_RATE / freq)))
    buf = np.random.uniform(-volume, volume, period).astype(np.float64)

    # Low-pass pre-filter passes: more passes = darker/warmer tone
    for _ in range(warmth):
        for i in range(period):
            buf[i] = 0.5 * (buf[i] + buf[(i + 1) % period])

    output = np.zeros(n_samples, dtype=np.float64)
    for i in range(n_samples):
        idx = i % period
        nxt = (idx + 1) % period
        output[i] = buf[idx]
        buf[idx] = brightness * 0.5 * (buf[idx] + buf[nxt])

    # 3 ms attack fade — sharper than the old 320-sample ramp
    fade_samples = min(int(0.003 * SAMPLE_RATE), n_samples)
    if fade_samples > 0:
        output[:fade_samples] *= np.linspace(0.0, 1.0, fade_samples)

    # Body resonance: exponentially-decaying sine adds acoustic warmth
    if body_mix > 0:
        decay = 4.0 / max(duration, 0.01)
        t = np.arange(n_samples) / SAMPLE_RATE
        output += body_mix * volume * np.exp(-decay * t) * np.sin(2.0 * np.pi * freq * t)

    return output.astype(np.float32)


def _string_params(string_idx: int):
    """Return (brightness, warmth, body_mix, volume) interpolated across the 6 strings."""
    t = string_idx / 5.0  # 0.0 = low E, 1.0 = high e
    brightness = random.uniform(0.992 + t * 0.006, 0.997 + t * 0.0025)
    warmth = round(3 - t * 3)          # 3 passes on low E, 0 on high e
    body_mix = 0.15 - t * 0.09         # 0.15 on low E, 0.06 on high e
    volume = random.uniform(0.55 - t * 0.10, 0.75 - t * 0.05)
    return brightness, warmth, body_mix, volume


def init_audio() -> bool:
    global AUDIO_CHANNELS
    if not AUDIO_AVAILABLE:
        return False
    try:
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
        mixer_cfg = pygame.mixer.get_init()
        AUDIO_CHANNELS = mixer_cfg[2] if mixer_cfg else 0
        return AUDIO_CHANNELS >= 1
    except Exception:
        AUDIO_CHANNELS = 0
        return False


def make_sound_array(mono):
    pcm = np.ascontiguousarray((mono * 32767).astype(np.int16))
    if AUDIO_CHANNELS == 1:
        return pcm
    if AUDIO_CHANNELS >= 2:
        return np.ascontiguousarray(np.repeat(pcm[:, np.newaxis], AUDIO_CHANNELS, axis=1))
    raise ValueError(f'Unsupported mixer channel count: {AUDIO_CHANNELS}')


def remember_sound(sound):
    ACTIVE_SOUNDS.append(sound)
    if len(ACTIVE_SOUNDS) > 24:
        del ACTIVE_SOUNDS[:-24]


def play_chord_audio(frets, volume=0.7):
    if not AUDIO_AVAILABLE or AUDIO_CHANNELS < 1:
        return

    def _play():
        try:
            active = [(i, f) for i, f in enumerate(frets) if f >= 0]
            strum_time = random.uniform(0.025, 0.055)
            delay_per = strum_time / max(len(active), 1)
            for string_index, fret in active:
                midi = STRING_MIDI[string_index] + fret
                brightness, warmth, body_mix, vol = _string_params(string_index)
                waveform = karplus_strong(midi, brightness=brightness, warmth=warmth,
                                         body_mix=body_mix, volume=vol)
                sound = pygame.sndarray.make_sound(make_sound_array(waveform))
                sound.set_volume(max(0.0, min(1.0, float(volume))))
                remember_sound(sound)
                sound.play()
                threading.Event().wait(delay_per)
        except Exception:
            pass

    threading.Thread(target=_play, daemon=True).start()


class GuitarApp(tk.Tk):
    NUM_STRINGS = 6
    FRETS_VIS = 6
    MAX_FRET = 17
    STR_SPACING = 54
    FRET_H = 72
    LEFT_PAD = 54
    RIGHT_PAD = 24
    TOP_PAD = 72
    BOT_PAD = 28

    def __init__(self):
        super().__init__()
        self.title('Guitar Fretboard Explorer')
        self.configure(bg=APP_BG)
        self.resizable(True, True)
        self.minsize(980, 650)

        self.mode = tk.StringVar(value='lookup')
        self.frets = [-1] * 6
        self.start_fret = 0
        self.status_var = tk.StringVar(value='Enter a chord name and press Show.')
        self.notes_var = tk.StringVar(value='')
        self.identify_banner_var = tk.StringVar(value='')
        self.chord_var = tk.StringVar()
        self.quick_root_var = tk.StringVar(value='C')
        self.quick_quality_var = tk.StringVar(value='')
        self.volume_var = tk.DoubleVar(value=70.0)
        self.audio_ok = init_audio()

        self._build_ui()
        self.after(80, self._draw_fretboard)

    def _build_ui(self):
        header = tk.Frame(self, bg=HEADER_BG, pady=10)
        header.pack(fill='x')
        tk.Label(header, text='Guitar Fretboard Explorer', bg=HEADER_BG, fg=ACCENT,
                 font=('Georgia', 18, 'bold')).pack(side='left', padx=20)
        if not self.audio_ok:
            tk.Label(header, text='Audio unavailable. Check pygame / numpy or your sound device.',
                     bg=HEADER_BG, fg='#996633', font=('Helvetica', 10)).pack(side='right', padx=16)

        body = tk.Frame(self, bg=APP_BG)
        body.pack(fill='both', expand=True)

        left = tk.Frame(body, bg=APP_BG)
        left.pack(side='left', fill='y', padx=(16, 8), pady=12)
        self._build_fretboard_panel(left)

        tk.Frame(body, bg=SEP_COLOR, width=1).pack(side='left', fill='y', pady=8)

        right = tk.Frame(body, bg=APP_BG)
        right.pack(side='left', fill='both', expand=True, padx=14, pady=12)
        self._build_controls(right)

    def _build_fretboard_panel(self, parent):
        canvas_width = self.LEFT_PAD + self.NUM_STRINGS * self.STR_SPACING + self.RIGHT_PAD
        canvas_height = self.TOP_PAD + self.FRETS_VIS * self.FRET_H + self.BOT_PAD

        wrap = tk.Frame(parent, bg=APP_BG)
        wrap.pack()

        self.fret_slider = tk.Scale(
            wrap,
            from_=0,
            to=self.MAX_FRET - self.FRETS_VIS,
            orient='vertical',
            command=self._on_slider,
            bg=APP_BG,
            fg=TEXT_DARK,
            troughcolor=PANEL_BG,
            activebackground=ACCENT_LT,
            highlightthickness=0,
            bd=0,
            length=canvas_height - 12,
            showvalue=False,
            sliderlength=34,
            width=18,
        )
        self.fret_slider.pack(side='left', padx=(0, 10), pady=6, fill='y')

        border = tk.Frame(wrap, bg=WOOD_EDGE, bd=4, relief='flat')
        border.pack(side='left')

        self.canvas = tk.Canvas(border, bg=APP_BG, width=canvas_width, height=canvas_height,
                                highlightthickness=0, cursor='crosshair')
        self.canvas.pack()
        self.canvas.bind('<Button-1>', self._on_click)
        self.canvas.bind('<Button-3>', self._on_right_click)
        self.canvas.bind('<MouseWheel>', self._on_mousewheel)
        self.canvas.bind('<Button-4>', self._on_mousewheel)
        self.canvas.bind('<Button-5>', self._on_mousewheel)
        self.canvas.bind('<Configure>', lambda _e: self._draw_fretboard())

        self.fret_lbl = tk.Label(parent, text='Frets 0 - 6', bg=APP_BG, fg=TEXT_LIGHT,
                                 font=('Helvetica', 10))
        self.fret_lbl.pack(pady=(8, 0))

    def _build_controls(self, parent):
        mode_frame = tk.Frame(parent, bg=APP_BG)
        mode_frame.pack(fill='x', pady=(0, 10))
        tk.Label(mode_frame, text='Mode:', bg=APP_BG, fg=TEXT_MID,
                 font=('Helvetica', 11)).pack(side='left', padx=(0, 8))
        for label, value in [('Chord Lookup', 'lookup'), ('Chord Identifier', 'identify')]:
            tk.Radiobutton(mode_frame, text=label, variable=self.mode, value=value,
                           command=self._on_mode_change, bg=APP_BG, fg=TEXT_DARK,
                           activebackground=APP_BG, selectcolor=APP_BG,
                           font=('Helvetica', 11), cursor='hand2').pack(side='left', padx=5)

        ttk.Separator(parent, orient='horizontal').pack(fill='x', pady=(0, 12))

        self.lookup_frame = tk.Frame(parent, bg=APP_BG)
        self.identify_frame = tk.Frame(parent, bg=APP_BG)
        self._build_lookup_panel(self.lookup_frame)
        self._build_identify_panel(self.identify_frame)
        self.lookup_frame.pack(fill='x')

        ttk.Separator(parent, orient='horizontal').pack(fill='x', pady=12)

        result = tk.Frame(parent, bg=PANEL_BG, highlightbackground=SEP_COLOR, highlightthickness=1)
        result.pack(fill='x', pady=(0, 10))
        tk.Label(result, text='Result', bg=PANEL_BG, fg=TEXT_LIGHT,
                 font=('Helvetica', 9, 'italic'), anchor='w').pack(fill='x', padx=10, pady=(6, 0))
        tk.Label(result, textvariable=self.status_var, bg=PANEL_BG, fg=TEXT_DARK,
                 font=('Helvetica', 13), anchor='w', wraplength=380,
                 justify='left').pack(fill='x', padx=10, pady=(2, 4))
        tk.Label(result, textvariable=self.notes_var, bg=PANEL_BG, fg=ACCENT,
                 font=('Helvetica', 12, 'bold'), anchor='w').pack(fill='x', padx=10, pady=(0, 8))

        ttk.Separator(parent, orient='horizontal').pack(fill='x', pady=(4, 10))
        self._build_reference(parent)

    def _build_lookup_panel(self, parent):
        tk.Label(parent, text='Enter a chord name:', bg=APP_BG, fg=TEXT_MID,
                 font=('Helvetica', 11)).pack(anchor='w', pady=(0, 4))

        row = tk.Frame(parent, bg=APP_BG)
        row.pack(fill='x', pady=(0, 8))
        self.chord_entry = tk.Entry(
            row,
            textvariable=self.chord_var,
            font=('Helvetica', 15, 'bold'),
            bg='white', fg=ACCENT, insertbackground=ACCENT,
            relief='flat', bd=6, width=11,
            highlightthickness=1,
            highlightbackground=SEP_COLOR,
            highlightcolor=ACCENT,
        )
        self.chord_entry.pack(side='left', padx=(0, 8))
        self.chord_entry.bind('<Return>', lambda _: self._lookup_chord())
        self.chord_entry.focus_set()

        self._btn('Show', self._lookup_chord, row, primary=True).pack(side='left', padx=3)
        self._btn('Play', self._play_current, row, green=True).pack(side='left', padx=3)

        volume_row = tk.Frame(parent, bg=APP_BG)
        volume_row.pack(fill='x', pady=(2, 10))
        tk.Label(volume_row, text='Volume', bg=APP_BG, fg=TEXT_LIGHT,
                 font=('Helvetica', 10, 'bold')).pack(anchor='w')
        volume_scale = tk.Scale(
            volume_row,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.volume_var,
            bg=APP_BG,
            fg=TEXT_DARK,
            troughcolor=PANEL_BG,
            activebackground=ACCENT_LT,
            highlightthickness=0,
            bd=0,
            length=210,
            sliderlength=22,
            showvalue=False,
        )
        volume_scale.pack(anchor='w')
        tk.Label(volume_row, text='Soft to loud guitar playback', bg=APP_BG, fg=TEXT_LIGHT,
                 font=('Helvetica', 9)).pack(anchor='w')

        tk.Label(parent, text='Quick chords:', bg=APP_BG, fg=TEXT_LIGHT,
                 font=('Helvetica', 9)).pack(anchor='w', pady=(6, 2))

        quick = tk.Frame(parent, bg=PANEL_BG, highlightbackground=SEP_COLOR, highlightthickness=1)
        quick.pack(fill='x', pady=(0, 4))

        tk.Label(quick, text='Root', bg=PANEL_BG, fg=TEXT_LIGHT,
                 font=('Helvetica', 9, 'italic')).pack(anchor='w', padx=10, pady=(8, 2))
        root_row = tk.Frame(quick, bg=PANEL_BG)
        root_row.pack(anchor='w', padx=8)
        for root in ['A', 'B', 'C', 'D', 'E', 'F', 'G']:
            tk.Radiobutton(root_row, text=root, variable=self.quick_root_var, value=root,
                           command=self._sync_quick_chord, indicatoron=False,
                           bg=PANEL_BG, fg=TEXT_DARK, activebackground=PANEL_BG,
                           selectcolor=PANEL_BG, font=('Helvetica', 10, 'bold'),
                           relief='flat', bd=0, padx=10, pady=4,
                           cursor='hand2').pack(side='left', padx=2, pady=2)

        tk.Label(quick, text='Quality', bg=PANEL_BG, fg=TEXT_LIGHT,
                 font=('Helvetica', 9, 'italic')).pack(anchor='w', padx=10, pady=(8, 2))
        qualities = [
            ('Major', ''), ('Minor', 'm'), ('7', '7'), ('maj7', 'maj7'),
            ('m7', 'm7'), ('sus2', 'sus2'), ('sus4', 'sus4'), ('dim', 'dim'),
            ('dim7', 'dim7'), ('aug', 'aug'), ('add9', 'add9'),
        ]
        for start in range(0, len(qualities), 4):
            q_row = tk.Frame(quick, bg=PANEL_BG)
            q_row.pack(anchor='w', padx=8)
            for label, value in qualities[start:start + 4]:
                tk.Radiobutton(q_row, text=label, variable=self.quick_quality_var, value=value,
                               command=self._sync_quick_chord, indicatoron=False,
                               bg=PANEL_BG, fg=TEXT_DARK, activebackground=PANEL_BG,
                               selectcolor=PANEL_BG, font=('Helvetica', 10),
                               relief='flat', bd=0, padx=10, pady=4,
                               cursor='hand2').pack(side='left', padx=2, pady=2)

    def _build_identify_panel(self, parent):
        tk.Label(parent, text='Click the fretboard to place notes. Right-click a string to mute it.',
                 bg=APP_BG, fg=TEXT_MID, font=('Helvetica', 11), justify='left',
                 wraplength=360).pack(anchor='w', pady=(0, 8))
        glow = tk.Frame(parent, bg='#f7e8b2', highlightbackground='#e1ae1e', highlightthickness=2)
        glow.pack(fill='x', pady=(0, 10))
        tk.Label(glow, textvariable=self.identify_banner_var, bg='#f7e8b2', fg='#7c4d1e',
                 font=('Georgia', 24, 'bold'), pady=10).pack()
        row = tk.Frame(parent, bg=APP_BG)
        row.pack(anchor='w')
        self._btn('Play', self._play_current, row, green=True).pack(side='left', padx=(0, 6))
        self._btn('Clear Board', self._clear_identify, row).pack(side='left')

    def _build_reference(self, parent):
        tk.Label(parent, text='Chord name formats', bg=APP_BG, fg=TEXT_LIGHT,
                 font=('Helvetica', 9, 'italic')).pack(anchor='w', pady=(0, 3))
        ref = tk.Frame(parent, bg=PANEL_BG, highlightbackground=SEP_COLOR, highlightthickness=1)
        ref.pack(fill='x')
        examples = [
            ('Major', 'C  D  E  F  G  A  B'),
            ('Minor', 'Am  Bm  C#m  Dbm'),
            ('7th', 'G7  Dm7  Fmaj7  Am7'),
            ('Sus', 'Asus2  Dsus4  Gsus4'),
            ('Other', 'Edim  Caug  Badd9  Cmaj9'),
        ]
        for label, chords in examples:
            row = tk.Frame(ref, bg=PANEL_BG)
            row.pack(fill='x', padx=10, pady=2)
            tk.Label(row, text=f'{label}:', width=7, anchor='w', bg=PANEL_BG,
                     fg=TEXT_LIGHT, font=('Helvetica', 9, 'italic')).pack(side='left')
            tk.Label(row, text=chords, anchor='w', bg=PANEL_BG, fg=TEXT_MID,
                     font=('Helvetica', 9)).pack(side='left')
        tk.Frame(ref, bg=PANEL_BG, height=6).pack()

    def _btn(self, text, command, parent, primary=False, green=False):
        if green:
            bg, fg, active = GREEN_BG, GREEN_FG, '#388e3c'
        elif primary:
            bg, fg, active = ACCENT, '#fff8f0', ACCENT_LT
        else:
            bg, fg, active = BTN_BG, TEXT_DARK, BTN_HOVER
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                         activebackground=active, font=('Helvetica', 11),
                         relief='flat', bd=0, padx=14, pady=6, cursor='hand2')

    def _sync_quick_chord(self):
        chord_name = self.quick_root_var.get() + self.quick_quality_var.get()
        self.chord_var.set(chord_name)
        self._lookup_chord()

    def _on_mode_change(self):
        current = self.mode.get()
        self.lookup_frame.pack_forget()
        self.identify_frame.pack_forget()
        (self.lookup_frame if current == 'lookup' else self.identify_frame).pack(fill='x')
        self.frets = [-1] * 6
        self._draw_fretboard()
        if current == 'lookup':
            self.status_var.set('Enter a chord name and press Show.')
            self.identify_banner_var.set('')
        else:
            self.status_var.set('Click the fretboard to place notes.')
            self.identify_banner_var.set('Pick notes')
        self.notes_var.set('')

    def _lookup_chord(self):
        name = self.chord_var.get().strip()
        if not name:
            self.status_var.set('Please type a chord name.')
            self.notes_var.set('')
            return
        voicing = get_voicing(name)
        if voicing is None:
            self.status_var.set(f'"{name}" not found. Try Am, G, F#m7, or Cmaj7.')
            self.notes_var.set('')
            return
        self.frets = voicing
        self._scroll_to_chord()
        self._draw_fretboard()
        self._play_current()

        parsed = parse_chord(name) or {}
        quality = parsed.get('quality', '')
        root = parsed.get('root', 0)
        note_names = interval_note_names(root, quality)
        self.status_var.set(f'Chord shown: {normalize_chord_name(name)}')
        self.notes_var.set('Chord tones:  ' + '   '.join(note_names) if note_names else '')

    def _clear_identify(self):
        self.frets = [-1] * 6
        self._draw_fretboard()
        self.status_var.set('Click the fretboard to place notes.')
        self.notes_var.set('')
        self.identify_banner_var.set('Pick notes')

    def _play_current(self):
        if self.audio_ok:
            play_chord_audio(self.frets, self.volume_var.get() / 100.0)
        else:
            self.status_var.set('Audio unavailable. Check pygame / numpy or your sound device.')

    def _on_slider(self, value):
        self.start_fret = int(float(value))
        self.fret_lbl.configure(text=f'Frets {self.start_fret} - {self.start_fret + self.FRETS_VIS}')
        self._draw_fretboard()

    def _on_mousewheel(self, event):
        if getattr(event, 'delta', 0):
            step = -1 if event.delta > 0 else 1
        elif getattr(event, 'num', None) == 4:
            step = -1
        else:
            step = 1
        new_value = max(0, min(self.MAX_FRET - self.FRETS_VIS, self.start_fret + step))
        if new_value != self.start_fret:
            self.fret_slider.set(new_value)

    def _scroll_to_chord(self):
        active = [fret for fret in self.frets if fret > 0]
        if not active:
            return
        low, high = min(active), max(active)
        if high > self.start_fret + self.FRETS_VIS:
            self.start_fret = max(0, high - self.FRETS_VIS)
        elif low > 0 and low <= self.start_fret:
            self.start_fret = max(0, low - 1)
        self.fret_slider.set(self.start_fret)
        self.fret_lbl.configure(text=f'Frets {self.start_fret} - {self.start_fret + self.FRETS_VIS}')

    def _hit_test(self, px, py):
        half = self.STR_SPACING * 0.47
        for string_index in range(self.NUM_STRINGS):
            sx = self._sx(string_index)
            if abs(px - sx) > half:
                continue
            if py < self.TOP_PAD:
                return string_index, 0
            for row in range(self.FRETS_VIS):
                y1 = self.TOP_PAD + row * self.FRET_H
                y2 = y1 + self.FRET_H
                if y1 <= py < y2:
                    return string_index, self.start_fret + row + 1
        return None

    def _on_click(self, event):
        if self.mode.get() != 'identify':
            return
        hit = self._hit_test(event.x, event.y)
        if hit is None:
            return
        string_index, fret = hit
        self.frets[string_index] = -1 if self.frets[string_index] == fret else fret
        self._draw_fretboard()
        self._update_identify()

    def _on_right_click(self, event):
        if self.mode.get() != 'identify':
            return
        hit = self._hit_test(event.x, event.y)
        if hit:
            self.frets[hit[0]] = -1
            self._draw_fretboard()
            self._update_identify()

    def _update_identify(self):
        active = [fret for fret in self.frets if fret >= 0]
        notes = note_names_for_frets(self.frets)
        if not active:
            self.status_var.set('Click the fretboard to place notes.')
            self.notes_var.set('')
            self.identify_banner_var.set('Pick notes')
            return
        result = identify_chord(self.frets)
        if result:
            self.status_var.set(f'Chord identified: {result}')
            self.notes_var.set('Notes played:  ' + '   '.join(notes))
            self.identify_banner_var.set(result)
        elif len(active) < 3:
            self.status_var.set('Keep adding notes.')
            self.notes_var.set('Notes played:  ' + '   '.join(notes))
            self.identify_banner_var.set('Listening...')
        else:
            self.status_var.set('Not a chord.')
            self.notes_var.set('Notes played:  ' + '   '.join(notes))
            self.identify_banner_var.set('Not a chord')

    def _sx(self, string_index: int) -> int:
        return self.LEFT_PAD + string_index * self.STR_SPACING + self.STR_SPACING // 2

    def _draw_fretboard(self):
        canvas = self.canvas
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 10 or height < 10:
            return
        canvas.delete('all')
        canvas.create_rectangle(0, 0, width, height, fill=APP_BG, outline='')

        fb_left = self._sx(0) - self.STR_SPACING // 2 + 2
        fb_right = self._sx(self.NUM_STRINGS - 1) + self.STR_SPACING // 2 - 2
        neck_top = self.TOP_PAD - 12
        neck_bottom = self.TOP_PAD + self.FRETS_VIS * self.FRET_H + 4

        canvas.create_rectangle(fb_left, neck_top, fb_right, neck_bottom, fill=WOOD_DARK, outline='')
        rng = random.Random(7 + self.start_fret)
        for _ in range(44):
            gy = rng.randint(neck_top, neck_bottom)
            thick = rng.randint(1, 3)
            shade = rng.choice(['#1f1005', '#160c03', '#251308', '#0e0802'])
            canvas.create_rectangle(fb_left, gy, fb_right, gy + thick, fill=shade, outline='')
        canvas.create_rectangle(fb_left, neck_top, fb_left + 5, neck_bottom, fill='#0a0501', outline='')
        canvas.create_rectangle(fb_right - 5, neck_top, fb_right, neck_bottom, fill='#0a0501', outline='')

        for row in range(self.FRETS_VIS + 1):
            fy = self.TOP_PAD + row * self.FRET_H
            canvas.create_line(fb_left, fy + 2, fb_right, fy + 2, fill=FRET_SHADOW, width=3)
            canvas.create_line(fb_left, fy, fb_right, fy, fill=FRET_WIRE, width=3)

        if self.start_fret == 0:
            nut_y = self.TOP_PAD
            canvas.create_rectangle(fb_left - 2, nut_y - 10, fb_right + 2, nut_y,
                                    fill=NUT_IVORY, outline=NUT_SHADOW, width=1)

        inlay_frets = {3, 5, 7, 9, 12, 15, 17}
        mid_x = (self._sx(1) + self._sx(4)) // 2
        r_inlay = 8
        for row in range(self.FRETS_VIS):
            abs_fret = self.start_fret + row + 1
            if abs_fret not in inlay_frets:
                continue
            iy = self.TOP_PAD + row * self.FRET_H + self.FRET_H // 2
            if abs_fret == 12:
                for ix in [self._sx(1) + 4, self._sx(4) - 4]:
                    canvas.create_oval(ix - r_inlay, iy - r_inlay, ix + r_inlay, iy + r_inlay,
                                       fill=INLAY_IVORY, outline=INLAY_EDGE, width=1)
            else:
                canvas.create_oval(mid_x - r_inlay, iy - r_inlay, mid_x + r_inlay, iy + r_inlay,
                                   fill=INLAY_IVORY, outline=INLAY_EDGE, width=1)

        for string_index in range(self.NUM_STRINGS):
            sx = self._sx(string_index)
            thickness = max(1.0, 3.6 - string_index * 0.5)
            canvas.create_line(sx, neck_top - 10, sx, neck_bottom, fill=STRING_CLR[string_index], width=thickness)

        for string_index in range(self.NUM_STRINGS):
            canvas.create_text(self._sx(string_index), 28, text=STRING_NAMES[string_index],
                               fill=TEXT_DARK, font=('Helvetica', 14, 'bold'))

        r_dot = 14
        symbol_y = self.TOP_PAD - 24
        for string_index in range(self.NUM_STRINGS):
            sx = self._sx(string_index)
            fret = self.frets[string_index]
            if fret == -1:
                d = 7
                canvas.create_line(sx - d, symbol_y - d, sx + d, symbol_y + d, fill=MUTE_CLR, width=2)
                canvas.create_line(sx + d, symbol_y - d, sx - d, symbol_y + d, fill=MUTE_CLR, width=2)
            elif fret == 0:
                r = 8
                canvas.create_oval(sx - r, symbol_y - r, sx + r, symbol_y + r, outline=OPEN_CLR, width=2)
            else:
                row = fret - self.start_fret
                if 1 <= row <= self.FRETS_VIS:
                    fy_mid = self.TOP_PAD + (row - 1) * self.FRET_H + self.FRET_H // 2
                    canvas.create_oval(sx - r_dot + 2, fy_mid - r_dot + 2, sx + r_dot + 2, fy_mid + r_dot + 2,
                                       fill='#0a0602', outline='')
                    canvas.create_oval(sx - r_dot, fy_mid - r_dot, sx + r_dot, fy_mid + r_dot,
                                       fill=DOT_GOLD, outline=DOT_EDGE, width=1.5)
                    note = NOTE_NAMES[(STRING_PITCHES[string_index] + fret) % 12]
                    canvas.create_text(sx, fy_mid, text=note, fill=DOT_TEXT_C,
                                       font=('Helvetica', 10, 'bold'))

        if self.mode.get() == 'identify':
            canvas.create_text(width // 2, height - 10,
                               text='click = add note    right-click = mute    mouse wheel = scroll neck',
                               fill='#504030', font=('Helvetica', 8))


def main():
    app = GuitarApp()
    app.mainloop()


if __name__ == '__main__':
    main()
