"""Music-theory tests for guitar_app. Run: python test_chords.py (or pytest)."""
from guitar_app import (
    CHORD_INTERVALS, NOTE_NAMES, OPEN_VOICINGS,
    get_voicing, identify_chord, note_names_for_frets, parse_chord,
)


def _expected_notes(chord_name):
    parsed = parse_chord(chord_name)
    return {(parsed['root'] + i) % 12 for i in CHORD_INTERVALS[parsed['quality']]}


def _voicing_notes(voicing):
    return {NOTE_NAMES.index(n) for n in note_names_for_frets(voicing)}


def test_open_voicings_play_correct_notes():
    for name, voicing in OPEN_VOICINGS.items():
        assert _voicing_notes(voicing) == _expected_notes(name), \
            f'{name} {voicing} plays {sorted(_voicing_notes(voicing))}, ' \
            f'expected {sorted(_expected_notes(name))}'


def test_computed_voicings():
    for chord in ['F#', 'C#', 'G#', 'D#', 'C#m', 'F#m7', 'Bmaj7', 'D#m']:
        v = get_voicing(chord)
        assert v is not None, f'{chord}: no voicing returned'
        assert _voicing_notes(v) == _expected_notes(chord), \
            f'{chord} -> {v} plays wrong notes'


def test_identify_roundtrip():
    for name, voicing in OPEN_VOICINGS.items():
        ident = identify_chord(voicing)
        assert ident is not None, f'{name}: not identified'
        assert _voicing_notes(voicing) == _expected_notes(ident), \
            f'{name} identified as {ident} but note sets differ'


if __name__ == '__main__':
    test_open_voicings_play_correct_notes()
    test_computed_voicings()
    test_identify_roundtrip()
    print(f'OK: {len(OPEN_VOICINGS)} open voicings + fallback + roundtrip')
