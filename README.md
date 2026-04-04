# Guitar Fretboard Explorer

Interactive desktop app for learning guitar notes, chord shapes, and fretboard logic.

Built with `tkinter`, `pygame`, and `numpy`.

## What It Does

### Chord Lookup
- Type a chord name like `C`, `Am`, `G7`, `Fmaj7`, `Bsus4`, or `Edim7`
- Show a playable guitar voicing on a vertical fretboard
- Display chord tones directly in the app
- Play the chord with synthesized guitar-style audio
- Pick quick chords using separate root and quality selectors

### Chord Identifier
- Click notes directly onto the fretboard
- Right-click strings to mute them
- Show the notes being played
- Identify matching chords in real time
- Display a large highlighted result banner for easy reading
- Say `Not a chord` when the selected notes do not form a supported chord

### Fretboard UI
- Large string labels above the neck: `E A D G B e`
- Wood grain only on the neck area for a more realistic guitar look
- First 6 frets visible at a time
- Vertical neck-position slider on the left
- Mouse-wheel scrolling up and down the neck
- Inlay markers and note labels on fretted positions

### Audio
- Built-in volume control
- Multi-channel `pygame` mixer support
- Synthesized plucked-string playback using a Karplus-Strong style algorithm

## Requirements

- Python 3.8+
- `tkinter` included with most Python installs
- `pygame`
- `numpy`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
python guitar_app.py
```

## Controls

| Action | Result |
|---|---|
| Type a chord and press `Enter` | Show that chord |
| Click `Show` | Display chord fingering |
| Click `Play` | Play current fingering |
| Adjust `Volume` | Change playback level |
| Click fretboard in Identify mode | Add or remove a note |
| Right-click a string in Identify mode | Mute that string |
| Use mouse wheel over fretboard | Scroll neck position |
| Drag vertical slider | Move up and down the neck |

## Supported Chord Types

- Major
- Minor
- 5
- 6 / m6
- 7 / maj7 / m7 / mmaj7
- dim / dim7 / hdim7
- aug / aug7
- sus2 / sus4 / 7sus4
- add9 / 9 / maj9 / m9
- 11 / 13
- 6/9

The app prefers known open voicings first, then falls back to movable shape logic and computed note-matching positions.

## Project Files

- `guitar_app.py` - main desktop application
- `requirements.txt` - Python dependencies
- `README.md` - project documentation

## Notes

- If there is no sound, first confirm Windows volume/output routing and that `pygame` can access your default playback device.
- The app supports mixer setups that report more than 2 output channels.
