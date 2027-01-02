"""Lamplight. F major, in three, 104 quarters a minute, about two and a half minutes.

A music box, a soft pad, a small plucked bass, a whistle and brushes. Everything is computed here, there are no samples.

python3 music/lamplight.py          # writes the track
python3 music/lamplight.py bars     # only prints the notes bar by bar, and what clashes
"""
import sys

import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d

from studio import RATE, bandpass, fade, finish, highpass, hz, lowpass, place, room, silence

BPM = 104
BARS = 80
WINDING = 3.1  # seconds before the first bar

# ---------------------------------------------------------------- the notes

HOME = 77  # F5
FIGURE = (-5, 0, 2, 7, 4)  # C5 F5 G5 C6 A5

# Each chord: bass and the other bass note, pad from low to high, the three low tines of the box, four high tines
CHORDS = {
    "F":      ("F2 C3",   "F3 A3 C4 G4",     "F3 C4 A4",   "F4 C6 G6 A5"),
    "F/A":    ("A2 C3",   "A3 C4 F4 G4",     "A3 C4 F4",   "A4 C6 G6 F6"),
    "Am7":    ("A2 E3",   "E3 A3 C4 G4",     "A3 E4 G4",   "A4 C6 E6 G5"),
    "Bbmaj7": ("Bb2 F2",  "F3 Bb3 D4 A4",    "Bb3 F4 A4",  "F4 F6 D6 A5"),
    "Bbmaj9": ("Bb2 F2",  "F3 C4 D4 A4",     "Bb3 F4 A4",  "Bb4 D6 C6 F6"),
    "Bb6":    ("Bb2 F2",  "G3 Bb3 D4 F4",    "Bb3 D4 G4",  "Bb4 D6 C6 F6"),
    "Bbm6":   ("Bb2 F2",  "F3 Bb3 Db4 G4",   "Bb3 F4 G4",  "Bb4 F6 Db6 Ab5"),
    "Bbm9":   ("Bb2 F2",  "Ab3 Db4 F4 Ab4",  "Bb3 F4 Ab4", "Bb4 Db6 F6 Ab5"),
    "C9sus":  ("C3 G2",   "G3 Bb3 D4 F4",    "C4 F4 Bb4",  "C5 Bb5 F6 D6"),
    "C9":     ("C3 G2",   "G3 Bb3 D4 E4",    "C4 E4 Bb4",  "C5 E6 Bb5 G6"),
    "D7":     ("F#2 A2",  "F#3 C4 D4 A4",    "F#3 C4 A4",  "D5 C6 F#6 A5"),
    "Dm9":    ("D3 A2",   "F3 A3 C4 E4",     "D4 A4 E4",   "D5 C6 E6 A5"),
    "Dm7":    ("D3 A2",   "A3 C4 D4 F4",     "D4 F4 A4",   "D5 C6 F6 A5"),
    "Gm7":    ("G2 D3",   "G3 Bb3 D4 F4",    "G3 D4 F4",   "G4 Bb5 F6 G5"),
    "Gm9":    ("G2 D3",   "G3 Bb3 D4 A4",    "G3 D4 F4",   "G4 D6 F6 A5"),
    "Gm11":   ("G2 D3",   "G3 C4 D4 F4",     "G3 C4 F4",   "G4 D6 F6 Bb5"),
    "Ebmaj9": ("Eb3 Bb2", "G3 Bb3 D4 F4",    "G4 Bb4 D5",  "G4 D6 G6 Bb5"),
    "A7":     ("A2 E3",   "G3 A3 C#4 G4",    "A3 C#4 G4",  "A4 C#6 G5 E6"),
    "Abmaj7": ("Ab2 Eb3", "G3 C4 Eb4 G4",    "Ab3 C4 G4",  "C5 Eb6 G5 G6"),
    "Ab/C":   ("C3 Ab2",  "Ab3 C4 Eb4 Ab4",  "C4 Eb4 Ab4", "C5 Ab5 C6 Eb6"),
    "Dbmaj9": ("Db3 Ab2", "Ab3 Db4 Eb4 Ab4", "Db4 F4 Ab4", "Db5 C6 F6 Eb6"),
    "Dbmaj7": ("Db3 Ab2", "Ab3 Db4 F4 Ab4",  "Db4 F4 Ab4", "Db5 C6 F6 Eb6"),
}

# One line per phrase. "Gm7:1 C9:2" shares a bar, by beats
HARMONY = """
F
F      | Am7    | Bbmaj7 | C9sus  | Bbmaj9 | D7     | Gm9    | C9
Dm7    | Am7    | Bbmaj7 | Dbmaj7 | C9sus  | Dm7    | Gm7:1 C9:2 | F
F      | Am7    | Bbmaj7 | Bbm6   | Gm11   | F/A    | Bb6    | C9sus
Ebmaj9 | Dm9    | Bbmaj7 | Dbmaj7 | C9sus  | F/A    | Gm7:1 C9:2 | Bbmaj9
Dm9    | Am7    | Gm7    | Bbmaj7 | Ebmaj9 | A7     | Abmaj7 | Gm7
F/A    | Bb6    | Gm9    | Bbm9   | Dbmaj9 | Ab/C   | C9sus  | C9
F      | Am7    | Bbmaj7 | C9sus  | Bbmaj9 | D7     | Gm7    | C9
Ebmaj9 | Dm9    | Bbmaj7 | Dbmaj7 | C9sus  | Dm7    | Gm7:1 C9:2 | F
Gm11   | F/A    | Bbmaj7 | Bbm6   | Bbmaj9 | Am7    | Gm9    | C9sus:1 C9:2
Dm7    | Am7    | Bbmaj7 | Dbmaj7 | C9sus  | Dm7    | C9
"""

# The tunes: bar, then notes with their beats, bar after bar. A dash is a rest. * is the FIGURE from its second note on, its first
# note is the last beat of the bar before
BOX = {
    0: "- 2, C5 1",
    1: "* | A5 2, G5 1 | F5 1.5, E5 .5, D5 1 | C5 2, C5 1 | * | A5 2, C6 1 | Bb5 1.5, A5 .5, F5 1 | G5 2, C5 1",
    9: "* | A5 2, C6 1 | D6 1.5, C6 .5, A5 1 | C6 3 | Bb5 1.5, A5 .5, G5 1 | A5 1, F5 1, D5 1 | F5 1, E5 1, G5 1 | F5 2, C5 1",
    17: "* | A5 1, C6 .5, A5 .5, G5 1 | F5 1.5, E5 .5, D5 1 | C5 2, C5 1 | * | A5 1.5, Bb5 .5, C6 1 | Bb5 1, A5 1, F5 1 | G5 2, C5 1",
    25: "* | A5 2, C6 1 | D6 1.5, C6 .5, A5 1 | C6 3 | Bb5 1.5, A5 .5, G5 1 | A5 1, F5 1, D5 1 | F5 1, E5 1, G5 1 | F5 3",
    48: "- 2, C5 1",
    49: "* | A5 2, G5 1 | F5 1.5, E5 .5, D5 1 | C5 2, C5 1 | * | A5 2, C6 1 | Bb5 1.5, A5 .5, F5 1 | G5 2, C6 1",
    64: "- 2, C5 1",
    65: "* | A5 3 | - 3 | - 2, C5 1 | * | A5 3 | - 3 | - 2, C5 1",
    73: "* | A5 2, C6 1 | D6 1.5, C6 .5, A5 1 | C6 3 | Bb5 1.5, A5 .5, G5 1 | A5 1, F5 1, D5 1 | F5 1, E5 1, G5 1",
}
# Here the box goes along an octave above the whistle
BOX_HIGH = {
    57: "* | A6 2, C7 1 | D7 1.5, F7 .5, D7 1 | C7 3 | Bb6 1.5, A6 .5, G6 1 | A6 1, F6 1, D6 1 | F6 1, E6 1, G6 1 | F6 3",
}
WHISTLE = {
    33: "- 1, A5 2 | G5 1.5, F5 .5, E5 1 | - 1, G5 2 | F5 1.5, E5 .5, D5 1 | - 1, F5 2 | E5 1, F5 1, A5 1 | C6 3 | Bb5 2, G5 1",
    41: "- 1, A5 2 | G5 1.5, F5 .5, C5 1 | - 1, D6 2 | C6 1.5, Bb5 .5, F5 1 | Ab5 2, F5 1 | Eb5 2, F5 1 | G5 3 | G5 1.5, - 1.5",
    49: "A4 3 | C5 2, E5 1 | D5 2, A4 1 | G4 1, A4 1, Bb4 1 | A4 3 | F#4 2, A4 1 | Bb4 2, D5 1 | E5 2, C5 1",
    57: "* | A5 2, C6 1 | D6 1.5, F6 .5, D6 1 | C6 3 | Bb5 1.5, A5 .5, G5 1 | A5 1, F5 1, D5 1 | F5 1, E5 1, G5 1 | F5 2.5, - .5",
    67: "F5 1.5, E5 .5, D5 1 | C5 2, - 1",
    71: "- 1, G5 2 | F5 1, E5 1, - 1",
}

# First and last bar of everyone
PAD = (9, 74)
BASS = (17, 68)
BRUSH = (25, 64)


def midi(name):
    """C4 is 60."""
    step = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]]
    return step + name.count("#") - name[1:].count("b") + 12 * int(name[-1]) + 12


def read(table):
    """A tune as a list of (beat, note, beats)."""
    notes = []
    for first, line in table.items():
        for bar, text in enumerate(line.split("|"), first):
            beat = 3.0 * bar
            if text.strip() == "*":
                octave = 12 if table is BOX_HIGH else 0
                for step, length in zip(FIGURE[1:4], (1.5, 0.5, 1)):
                    notes.append((beat, HOME + octave + step, length))
                    beat += length
            else:
                for item in text.split(","):
                    name, length = item.split()
                    if name != "-":
                        notes.append((beat, midi(name), float(length)))
                    beat += float(length)
            if beat != 3 * bar + 3:
                raise ValueError(f"Bar {bar} is not full: {text}")
    return sorted(notes)


def harmony():
    """All chords as (beat, name, beats)."""
    chords = []
    for bar, text in enumerate(text for line in HARMONY.strip().splitlines() for text in line.split("|")):
        beat = 3.0 * bar
        for item in text.split():
            name, _, length = item.partition(":")
            chords.append((beat, name, float(length or 3)))
            beat += chords[-1][2]
    return chords


def notes_of(name, row):
    return [midi(n) for n in CHORDS[name][row].split()]


def accompaniment():
    """The low and high tines of the box, as (beat, note, velocity)."""
    notes = []
    tune = {(beat, note % 12) for beat, note, _ in read(BOX)}
    for beat, name, length in harmony():
        bar = int(beat // 3)
        low, high = notes_of(name, 2), notes_of(name, 3)
        if 1 <= bar <= 32 or bar >= 73:
            plan = [(0, low[0], 0.50), (1, low[1], 0.30), (2, low[2], 0.34)]
            if bar in (4, 12, 20, 28):  # the tune rests, so the comb moves
                plan = [(0, low[0], 0.50), (1, low[1], 0.30), (1.5, low[2], 0.34), (2, low[1] + 12, 0.28)]
            if length == 1:
                plan = [(0, low[0], 0.46)]
            if length == 2:
                plan = [(0, low[0], 0.46), (1, low[1], 0.30)]
            if 73 <= bar <= 78 and bar % 2 == 0:
                plan = plan[:2]
            if bar == 79:
                plan = [(0, low[0], 0.50), (1, low[2], 0.30)]
        elif 33 <= bar <= 48:
            plan = [(0, high[0], 0.42), (0.5, high[1], 0.34), (1, high[2], 0.30), (2, high[3], 0.26)]
            if bar % 2 == 0:
                plan = [(0, high[0], 0.42), (1, high[2], 0.28), (2, high[1], 0.30)]
            if bar in (39, 47):
                plan = [(0, high[0], 0.42), (0.5, high[3], 0.3), (1, high[1], 0.32), (1.5, high[2], 0.34), (2, high[1], 0.28)]
            if bar == 48:
                plan = plan[:2]
        elif 49 <= bar <= 56:
            plan = [(1, low[1], 0.28), (2, low[2], 0.30)]
        elif 57 <= bar <= 64:
            plan = [(1, low[1], 0.28), (2, low[2], 0.30)] if length == 3 else []
        elif bar in (66, 70):
            plan = [(0, low[0], 0.40), (1, low[1], 0.30), (2, low[2], 0.30)]
        elif bar in (67, 68, 71, 72):
            plan = [(0, low[0], 0.36), (1, high[1], 0.24)][:int(length)]
        elif bar in (65, 69):
            plan = [(0, low[0], 0.42), (2, low[2], 0.28)]
        else:
            plan = []
        notes += [(beat + at, note, velocity) for at, note, velocity in plan if (beat + at, note % 12) not in tune]
    return sorted(notes)


def pad_notes():
    """Chords as four voices. A voice that stays on its note goes on sounding."""
    held = [None] * 4
    notes = []
    for beat, name, length in harmony():
        if not PAD[0] <= beat // 3 <= PAD[1]:
            continue
        for voice, note in enumerate(notes_of(name, 1)):
            last = held[voice]
            if last and last[1] == note and last[2] < 12:
                last[2] += length
            else:
                held[voice] = [beat, note, length, voice]
                notes.append(held[voice])
    return notes


def bass_notes():
    notes = []
    for beat, name, length in harmony():
        bar = int(beat // 3)
        if not BASS[0] <= bar <= BASS[1]:
            continue
        root, other = notes_of(name, 0)
        if length < 3:
            notes.append((beat, root, length, 0.75))
            continue
        busy = bar % 2 == 0 if bar < 33 else bar % 4 == 0 if bar < 49 else bar < 65
        notes.append((beat, root, 2.0 if busy else 2.8, 0.85))
        if busy:
            notes.append((beat + 2, other, 0.95, 0.55))
    return notes


# ---------------------------------------------------------------- time

LAST = 3 * 79 + 2  # the beat of the last note


def _clock():
    """When each beat comes, in seconds, on a fine grid."""
    beats = np.arange(0, 3 * BARS + 3, 1 / 32)
    speed = 1 - 0.30 * np.exp(-np.maximum(beats - 2, 0) / 3.0)  # gets going
    speed *= 1 + 0.010 * np.sin(2 * np.pi * beats / 24 - 0.8)
    for bar, depth in ((16, 0.03), (32, 0.05), (48, 0.07), (64, 0.05), (72, 0.05)):  # takes a breath
        speed *= 1 - depth * np.exp(-((beats - 3 * bar - 2) / 1.6) ** 2)
    speed *= 1 - 0.70 * np.clip((beats - 3 * 71) / (LAST - 3 * 71), 0, 1) ** 1.7  # runs down
    seconds = np.concatenate([[0], np.cumsum(60 / BPM / 32 / speed[:-1])])
    return beats, seconds + WINDING - 2 * 60 / BPM, speed


BEATS, SECONDS, SPEED = _clock()


def at(beat):
    return np.interp(beat, BEATS, SECONDS)


LENGTH = float(at(LAST)) + 5.0


# ---------------------------------------------------------------- the instruments

def tine(note, velocity, seconds, random, longer=1.0):
    """A steel tooth of the comb: a pure tone, weak high partials that are no multiples of it, and the pin that lets go."""
    tuned = np.random.default_rng(note)  # each tooth is always out of tune in the same way
    f = hz(note + tuned.normal(0, 0.025))
    life = np.clip(5.4 * (523 / f) ** 0.55, 1.2, 6.5) * longer
    n = int(min(seconds, life * 1.1) * RATE)
    t = np.arange(n) / RATE
    bright = velocity ** 1.3
    x = np.zeros(n)
    for ratio, level, lasts in ((1, 1.0, 1.0), (1 + tuned.uniform(0.0006, 0.0014), 0.22, 0.75), (2.003, 0.11 + 0.14 * bright, 0.30),
                                (3.04, 0.05 * bright, 0.18), (tuned.uniform(6.1, 6.4), 0.42 * bright, 0.07),
                                (tuned.uniform(17.2, 17.7), 0.10 * bright, 0.02)):
        if f * ratio < 11000:
            x += level * np.sin(2 * np.pi * f * ratio * t + tuned.uniform(0, 1)) * 10 ** (-3 * t / (life * lasts))
    x *= 1 - np.exp(-t / 0.0011)
    # The pin scrapes along the tooth, then the wood answers
    k = min(n, int(0.05 * RATE))
    scrape = bandpass(random.standard_normal(k), 1800, 5200) * np.exp(-t[:k] / 0.006) * np.minimum(1, t[:k] / 0.002)
    x[:k] += 0.10 * (0.4 + bright) * scrape
    for wood, level in ((310, 0.10), (545, 0.07), (890, 0.05)):
        x[:k] += level * np.sin(2 * np.pi * wood * t[:k]) * np.exp(-t[:k] / 0.011)
    return velocity * fade(x, 0.0006, min(0.03, n / RATE / 3))


def music_box(random):
    """Returns the tune and the accompaniment, one sound each."""
    notes = [(beat, note, None, length, 0) for beat, note, length in read(BOX)]
    notes += [(beat, note, None, length, 0) for beat, note, length in read(BOX_HIGH)]
    notes += [(beat, note, velocity, 0, 1) for beat, note, velocity in accompaniment()]
    plucks = []
    for beat, note, velocity, length, part in sorted(notes, key=lambda n: n[:2]):
        if velocity is None:
            velocity = 0.80 + 0.10 * (beat % 3 == 0) + 0.05 * (length >= 2) - 0.10 * (length < 1)
            if note > 84 and part == 0 and 57 * 3 <= beat < 65 * 3:
                velocity *= 0.66
        loose = 0.007 + 0.016 * np.exp(-beat / 9) + 0.02 * np.clip((beat - 225) / 15, 0, 1)  # the first and last turns are uneven
        tired = 1 - 0.30 * np.clip((beat - 213) / (LAST - 213), 0, 1)
        tired *= np.interp(beat / 3, (8, 9, 17, 25, 33, 49, 64, 65), (0.66, 0.74, 0.84, 0.92, 1, 1, 1, 0.82))  # closer as more join in
        plucks.append((float(at(beat)) + random.normal(0, loose), note, velocity * tired * random.uniform(0.92, 1.06), part))
    tracks = silence(LENGTH), silence(LENGTH)
    plucks.sort()
    for i, (when, note, velocity, part) in enumerate(plucks):
        # A tooth that is plucked again stops ringing first
        again = next((p[0] for p in plucks[i + 1:] if p[1] == note), when + 99)
        place(tracks[part], tine(note, velocity, max(0.05, again - when - 0.012), random, 1.5 if i == len(plucks) - 1 else 1.0), when)
    return tracks


def mechanism(random):
    """The key that winds it up, the wheels while it plays, and the stop."""
    track = silence(LENGTH)

    def tick(pitch, seconds):
        t = np.arange(int(0.05 * RATE)) / RATE
        x = np.sin(2 * np.pi * pitch * t) + 0.6 * np.sin(2 * np.pi * pitch * 2.71 * t) + 0.5 * random.standard_normal(len(t))
        return fade(lowpass(x, 5200) * np.exp(-t / seconds), 0.0015, 0.01)

    when = 0.12
    for turn, clicks in enumerate((6, 7, 5)):
        for i in range(clicks):
            place(track, tick(1500 + 60 * i + 50 * turn + random.normal(0, 30), 0.005), when, random.uniform(0.5, 0.8) * (0.7 + 0.08 * i))
            when += 0.062 + 0.006 * i + random.normal(0, 0.004)
        when += 0.26
    # Wheels: a tick for every eighth, and a little whirr that is as fast as the tune
    first, last = float(at(1.0)), float(at(LAST)) + 1.35
    for i, beat in enumerate(np.arange(1.0, LAST + 0.1, 0.5)):
        place(track, tick(2300 if i % 2 else 2050, 0.004), float(at(beat)) + 0.03 + random.normal(0, 0.003), random.uniform(0.12, 0.2))
    t = np.arange(len(track)) / RATE
    turns = np.interp(t, SECONDS, BEATS)
    whirr = bandpass(random.standard_normal(len(t)), 1400, 4200) * (0.55 + 0.45 * np.sin(2 * np.pi * 6 * turns)) * (1 + 0.5 * np.sin(np.pi * turns))
    whirr *= np.interp(t, [first, first + 0.4, last - 1.5, last], [0, 1, 0.6, 0])
    track += 0.022 * whirr * np.interp(t, SECONDS, SPEED)
    place(track, tick(620, 0.012), last, 0.4)
    place(track, tick(1350, 0.006), last + 0.07, 0.15)
    return track


def pad(random):
    """Two slightly different saws for each voice through a filter that opens and closes slowly."""
    track = silence(LENGTH)
    size = 2048
    cycle = np.arange(size + 1) / size

    def wave(cutoff, f):
        k = np.arange(1, 25)
        k = k[k * f < 9000]
        strength = 1 / k / np.sqrt(1 + (k * f / cutoff) ** 4)
        return (strength[:, None] * np.sin(2 * np.pi * k[:, None] * cycle + 0.3 * k[:, None])).sum(axis=0)

    for beat, note, beats, voice in pad_notes():
        bar = beat / 3
        start = float(at(beat)) - 0.10 + random.normal(0, 0.03)
        held = float(at(beat + beats)) - start
        n = int((held + 1.3) * RATE)
        t = np.arange(n) / RATE
        rise, fall = 0.55 if bar > 10 else 1.4, 1.2
        envelope = np.minimum(1, t / rise)
        envelope = np.sin(envelope * np.pi / 2) ** 2
        envelope *= np.where(t > held, np.cos(np.clip((t - held) / fall, 0, 1) * np.pi / 2) ** 2, 1)
        open_ = np.interp(start + t, [float(at(3 * b)) for b in (9, 17, 33, 49, 57, 65, 74)], [0.05, 0.2, 0.25, 0.55, 0.9, 0.4, 0.0])
        open_ = np.clip(open_ + 0.12 * np.sin(2 * np.pi * 0.11 * (start + t) + voice), 0, 1)
        x = np.zeros(n)
        f = hz(note)
        dark, light = wave(480, f), wave(1500, f)
        for cents in (-5.5, 4.5):
            drift = cents + 1.8 * np.sin(2 * np.pi * random.uniform(0.12, 0.3) * t + random.uniform(0, 6))
            phase = (np.cumsum(f * 2 ** (drift / 1200)) / RATE + random.uniform()) % 1
            x += (1 - open_) * np.interp(phase, cycle, dark) + open_ * np.interp(phase, cycle, light)
        place(track, x * envelope * (0.9, 1.0, 0.95, 0.75)[voice] * np.interp(bar, (48, 50, 56, 58, 64, 66), (1, 1.1, 1.1, 1.3, 1.3, 1)), start)
    return highpass(track, 130)


def plucked_bass(random):
    """A short, soft string. Plucked harder it has more overtones."""
    track = silence(LENGTH)
    for beat, note, beats, velocity in bass_notes():
        start = float(at(beat)) + random.normal(0.004, 0.006)
        held = float(at(beat + beats)) - float(at(beat))
        t = np.arange(int((held + 0.12) * RATE)) / RATE
        velocity *= random.uniform(0.92, 1.05)
        f = hz(note + random.normal(0, 0.02))
        x = np.zeros(len(t))
        for k in range(1, 15):
            level = abs(np.sin(np.pi * k * 0.21)) / k ** (2.3 - 0.9 * velocity)
            x += level * np.sin(2 * np.pi * f * k * np.sqrt(1 + 0.00025 * k * k) * t) * np.exp(-t / (1.1 / (1 + 0.45 * (k - 1))))
        x *= 1 - np.exp(-t / 0.004)
        thumb = lowpass(random.standard_normal(len(t)), 700) * np.exp(-t / 0.012) * np.minimum(1, t / 0.003)
        x += 0.25 * velocity * thumb
        x *= np.where(t > held, np.cos(np.clip((t - held) / 0.12, 0, 1) * np.pi / 2) ** 2, 1)
        place(track, fade(x, 0.001, 0.01), start, velocity)
    return lowpass(track, 1800)


def whistle(random):
    """One breath for each phrase: notes glide into each other, and the vibrato only comes when a note is held."""
    rate = 441
    n = int(LENGTH * rate) + 1
    t = np.arange(n) / rate
    pitch, level, shake = np.full(n, 76.0), np.zeros(n), np.zeros(n)
    notes = read(WHISTLE)
    for i, (beat, note, beats) in enumerate(notes):
        bar = beat / 3
        start, end = float(at(beat)) + random.normal(0.012, 0.010), float(at(beat + beats))
        tied = i + 1 < len(notes) and notes[i + 1][0] == beat + beats
        begins = i == 0 or notes[i - 1][0] + notes[i - 1][2] != beat
        a, b = np.searchsorted(t, (start, end if tied else end - 0.06))
        pitch[a - (20 if begins else 0):] = note
        u = np.linspace(0, 1, b - a)
        loud = (0.56 if 49 <= bar < 56.6 else 0.88) * (1.0 if bar < 65 else 0.75) * (1.12 if 56.6 < bar < 65 else 1) * (0.8 if bar < 35 else 1)
        loud *= random.uniform(0.94, 1.04) * (0.9 if beats < 1 else 1)
        level[a:b] = loud * (0.80 + 0.20 * np.sin(np.pi * np.minimum(1, u * 1.15)))
        if begins:
            level[a:b] *= np.minimum(1, (t[a:b] - t[a]) / 0.11 + 0.15)
            pitch[a:b] -= 0.35 * np.exp(-(t[a:b] - t[a]) / 0.05)  # comes from a little below
        elif a > 4:
            level[a - 4:a + 8] *= 0.72
        shake[a:b] = np.clip((t[a:b] - t[a] - 0.35) / 0.6, 0, 1)
    pitch = gaussian_filter1d(pitch, 0.014 * rate)
    level = gaussian_filter1d(level, 0.022 * rate)
    shake = gaussian_filter1d(shake, 0.05 * rate)
    wander = gaussian_filter1d(random.standard_normal(n), 0.25 * rate)
    wander /= wander.std()
    beatings = np.sin(2 * np.pi * np.cumsum(4.7 + 0.25 * wander) / rate)
    pitch += 0.09 * shake * beatings + 0.03 * wander
    level *= 1 + 0.06 * shake * beatings + 0.03 * wander
    fine = np.arange(int(round(LENGTH * RATE))) / RATE
    phase = 2 * np.pi * np.cumsum(hz(np.interp(fine, t, pitch))) / RATE
    level = np.interp(fine, t, level)
    x = np.sin(phase) + 0.07 * level * np.sin(2 * phase) + 0.20 * level ** 1.5 * np.sin(3 * phase + 0.4) + 0.05 * level ** 2 * np.sin(5 * phase)
    breath = bandpass(random.standard_normal(len(fine)), 700, 3200, 1)
    return level * (x + 0.035 * breath)


def brushes(random):
    """A stroke over the drum on one, two light touches after it."""
    track = silence(LENGTH)
    for bar in range(BRUSH[0], BRUSH[1] + 1):
        grow = np.interp(bar, (25, 28, 33, 49, 57, 64), (0.45, 0.8, 0.7, 0.9, 1.0, 0.8))
        beat = 60 / BPM
        t = np.arange(int(1.5 * beat * RATE)) / RATE
        u = t / t[-1]
        sweep = bandpass(random.standard_normal(len(t)), 900, 4200, 1) * np.sin(np.pi * u ** 0.6) ** 2
        place(track, sweep, float(at(3 * bar)) - 0.10, 0.42 * grow)
        for on, level in ((1, 0.8), (2, 1.0)) if bar % 4 or bar < 33 else ((1, 0.8), (2, 0.9), (2.5, 0.6)):
            t = np.arange(int(0.16 * RATE)) / RATE
            touch = bandpass(random.standard_normal(len(t)), 1300, 5200, 1) * np.minimum(1, t / 0.006) * np.exp(-t / 0.035)
            skin = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.03) * np.minimum(1, t / 0.004)
            when = float(at(3 * bar + on)) + random.normal(0.006, 0.006)
            place(track, fade(touch + 0.35 * skin, 0.001, 0.02), when, level * grow * random.uniform(0.85, 1.1))
    return lowpass(track, 6500, 1)


# ---------------------------------------------------------------- the mix

# How loud each one is when it plays, in dB, and how much of the room is on it. Little on the whistle: a steady tone with vibrato
# swells and dips in a room
LEVELS = {"tune": (-18, 0.13), "comb": (-26, 0.16), "pad": (-22.5, 0.20), "bass": (-23, 0.03), "whistle": (-17, 0.075), "brush": (-34, 0.10),
          "wheels": (-45, 0.05)}


def stems():
    sounds = {}
    sounds["tune"], sounds["comb"] = music_box(np.random.default_rng(11))
    sounds["wheels"] = mechanism(np.random.default_rng(12))
    sounds["pad"] = pad(np.random.default_rng(13))
    sounds["bass"] = plucked_bass(np.random.default_rng(14))
    sounds["whistle"] = whistle(np.random.default_rng(15))
    sounds["brush"] = brushes(np.random.default_rng(16))
    size = int(0.4 * RATE)
    t = np.arange(len(sounds["tune"])) / RATE
    # Close and dry at the beginning and at the end
    far = np.interp(t, [float(at(3 * b)) for b in (8, 20, 49, 64, 76)], [0.35, 0.8, 1.0, 1.0, 0.5])
    done = {}
    for name, x in sounds.items():
        level, wet = LEVELS[name]
        blocks = np.sqrt(np.mean(x[:len(x) // size * size].reshape(-1, size) ** 2, axis=1))
        x = x * 10 ** (level / 20) / np.sqrt(np.mean(blocks[blocks > 0.1 * blocks.max()] ** 2))
        done[name] = x + room(highpass(x, 180) * wet * far, 1.9, 3500, 0.016, seed=5)
    return done


def main():
    sounds = stems()
    mix = lowpass(sum(sounds.values()), 9000, 1)
    finish("lamplight", fade(mix, 0.0, 1.5))


# ---------------------------------------------------------------- a look at the notes

def print_bars():
    names = "C Db D Eb E F Gb G Ab A Bb B".split()
    name = lambda note: names[note % 12] + str(note // 12 - 1)
    parts = {"tune": read(BOX) + read(BOX_HIGH), "whistle": read(WHISTLE), "comb": [(b, n, 1.0) for b, n, _ in accompaniment()],
             "pad": [n[:3] for n in pad_notes()], "bass": [n[:3] for n in bass_notes()]}
    chords = harmony()
    for bar in range(BARS):
        row = [f"{bar:3} {float(at(3 * bar)):6.1f}s", "/".join(c for b, c, _ in chords if b // 3 == bar).ljust(9)]
        for part, notes in parts.items():
            here = " ".join(name(n) for b, n, _ in notes if b // 3 == bar)
            if here:
                row.append(f"{part}: {here}")
        print("  ".join(row))
    every = [(b, b + length, n, part) for part, notes in parts.items() for b, n, length in notes]
    for i, (a, b, n, part) in enumerate(every):
        for c, d, m, other in every[i + 1:]:
            together = min(b, d) - max(a, c)
            if together > 0.01 and abs(n - m) in (1, 13, 25):
                print(f"  ! bar {int(max(a, c) // 3)} beat {max(a, c) % 3 + 1}: {part} {name(n)} and {other} {name(m)} for {together} beats")


if __name__ == "__main__":
    print_bars() if sys.argv[1:] == ["bars"] else main()
