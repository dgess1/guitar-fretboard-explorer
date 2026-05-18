# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

```bash
pip install -r requirements.txt
python guitar_app.py
```

Requires Python 3.8+ and tkinter (included with standard Python). Audio features depend on pygame and numpy; the app degrades gracefully if they're missing.

## Architecture

Everything lives in `guitar_app.py` (~817 lines). There are no tests and no packaging config.

The file is organized in four layers, top to bottom:

**Music theory constants and helpers (lines 23–249)**
- `CHORD_INTERVALS` — 14 chord types mapped to semitone sets
- `OPEN_VOICINGS` — 70+ pre-computed open-position fret arrays (6 strings, `None` = muted)
- `E_SHAPE` / `A_SHAPE` — movable barre chord templates for computed voicings
- `normalize_chord_name()`, `parse_chord()`, `get_voicing()`, `identify_chord()` — the core music logic

**Audio synthesis (lines 252–317)**
- `karplus_strong()` — generates a plucked-string waveform via the Karplus-Strong algorithm
- `play_chord_audio()` — runs playback in a thread to avoid blocking the UI; keeps sound objects in `ACTIVE_SOUNDS` to prevent premature GC

**GUI — `GuitarApp(tk.Tk)` class (lines 319–808)**
- Canvas-based fretboard (wood-grain texture drawn with rectangles/ovals)
- Two modes toggled by radio buttons: **Chord Lookup** (text → voicing) and **Chord Identifier** (click frets → chord name)
- Left-click places a note; right-click mutes a string; mouse wheel scrolls fret position

**Entry point (lines 810–816)**
- `main()` constructs `GuitarApp` and calls `mainloop()`

## Key Data Conventions

- Strings are indexed `0–5` = low E to high e throughout the codebase
- `STRING_PITCHES = [4, 9, 2, 7, 11, 4]` — pitch class (0–11) of each open string
- `STRING_MIDI = [40, 45, 50, 55, 59, 64]` — MIDI note number of each open string
- Voicings are lists of 6 integers or `None` (muted); fret `0` means open
- Chord names use sharps internally (`C#`, not `Db`); `normalize_chord_name()` handles flat aliases
