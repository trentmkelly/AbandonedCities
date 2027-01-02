"""fathom: very slow, C minor with a middle in C major, about 60 beats a minute.

Pads and a bass that swell with each bar, two kinds of bells, a low pulse, and one voice that glides from note to note.
Everything is computed here, no samples.

    bars  1- 6   deep bells over the first chords
    bars  7-14   the tune, sung by the voice
    bars 15-22   darker: deep bells again, then only falling glass and low calls
    bars 23-30   the glass plays the tune, the voice finishes it and holds its last note
    bars 31-43   C major: deep bells, then the whole tune with another ending
    bars 44-49   back to C minor, and out
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d

import studio
from studio import RATE, bandpass, fade, highpass, hz, lowpass, place, room, silence

random = np.random.default_rng(1871)

# ---------------------------------------------------------------- time

BPM = 60
BARS = 49
RING = 8.5  # seconds after the last bar
# How long a bar is compared with the others. It hesitates before each new part, and slows down at the end
STRETCH = {6: 1.03, 14: 1.06, 22: 1.05, 29: 1.02, 30: 1.10, 38: 0.98, 39: 1.02, 42: 1.06, 43: 1.06, 46: 1.03, 47: 1.05, 48: 1.08, 49: 1.1}
BAR_START = np.concatenate([[0.0], np.cumsum([4 * 60 / BPM * STRETCH.get(b + 1, 1.0) for b in range(BARS)])]) + 0.4
LENGTH = BAR_START[-1] + RING


def at(bar, beat=1.0):
    """Seconds at which a beat starts. Both count from 1, and a beat may be larger than 4."""
    whole = bar - 1 + (beat - 1) / 4
    return float(np.interp(whole, np.arange(BARS + 1), BAR_START))


def midi(name):
    """'Eb4' to 63"""
    step = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]]
    return step - name.count("b") + 12 * (int(name[-1]) + 1)


# ---------------------------------------------------------------- notes

# bar: chord, bass, the voices of the pad from low to high
CHORDS = {
    1: ("Cm9", "C2", "Eb3 G3 Bb3 D4"),
    2: ("Cm9", "C2", "Eb3 G3 Bb3 D4"),
    3: ("Abmaj9", "Ab1", "Eb3 G3 Bb3 C4"),
    4: ("Abmaj9", "Ab1", "Eb3 G3 Bb3 C4"),
    5: ("Fm7", "F2", "Eb3 Ab3 C4 Eb4"),
    6: ("Gm7", "G1", "D3 F3 Bb3 D4"),

    7: ("Cm7", "C2", "Eb3 G3 Bb3 C4"),
    8: ("Cm9/Bb", "Bb1", "Eb3 G3 C4 D4"),
    9: ("F9/A", "A1", "F3 G3 C4 Eb4"),
    10: ("Am7b5", "A1", "Eb3 G3 C4 D4"),
    11: ("Abmaj7", "Ab1", "Eb3 G3 C4 Eb4"),
    12: ("Ebmaj7/G", "G1", "Eb3 G3 Bb3 D4"),
    13: ("Fm7", "F2", "Eb3 Ab3 C4 Eb4"),
    14: ("Gm7", "G1", "D3 F3 Bb3 C4"),

    15: ("Ebm7", "Eb2", "Db3 Gb3 Bb3 Eb4"),
    16: ("Bbm/Db", "Db2", "Db3 F3 Bb3 Eb4"),
    17: ("Gbmaj7", "Gb1", "Db3 F3 Bb3 Db4"),
    18: ("Gm7", "G1", "D3 F3 Bb3 D4"),
    19: ("Cm9", "C2", "Eb3 G3 Bb3 D4"),
    20: ("Am7b5", "A1", "Eb3 G3 C4 D4"),
    21: ("Abmaj7#11", "Ab1", "Eb3 G3 C4 D4"),
    22: ("G7sus", "G1", "D3 F3 C4 D4"),

    23: ("Cm7", "C2", "Eb3 G3 Bb3 C4"),
    24: ("Cm9/Bb", "Bb1", "Eb3 G3 C4 D4"),
    25: ("F9/A", "A1", "F3 G3 C4 Eb4"),
    26: ("Am7b5", "A1", "Eb3 G3 C4 D4"),
    27: ("Abmaj7", "Ab1", "Eb3 G3 C4 Eb4"),
    28: ("Fm7", "F2", "Eb3 Ab3 C4 Eb4"),
    29: ("Dbmaj9", "Db2", "F3 Ab3 C4 Eb4"),
    30: ("Dbmaj9", "Db2", "F3 Ab3 C4 Eb4"),

    31: ("Cadd9", "C2", "E3 G3 C4 D4"),
    32: ("Am7", "A1", "E3 G3 C4 C5"),
    33: ("F", "F2", "F3 A3 C4 C5"),
    34: ("C/E", "E2", "E3 G3 C4 G4"),
    35: ("Cadd9", "C2", "E3 G3 C4 D4"),
    36: ("Am7", "A1", "E3 G3 C4 E4"),
    37: ("F6", "F2", "F3 A3 C4 D4"),
    38: ("Dm9", "D2", "F3 A3 C4 E4"),
    39: ("Fmaj7", "F2", "F3 A3 C4 E4"),
    40: ("Em7", "E2", "E3 G3 B3 D4"),
    41: ("Fmaj7", "F2", "F3 A3 C4 E4"),
    42: ("Fm6", "F2", "D3 Ab3 C4 D4"),
    43: ("Csus2", "C2", "D3 G3 C4 D4"),

    44: ("Cm9", "C2", "Eb3 G3 C4 D4"),
    45: ("Abmaj7", "Ab1", "Eb3 G3 C4 Eb4"),
    46: ("Fm7", "F2", "Eb3 Ab3 C4 Eb4"),
    47: ("Cm9", "C2", "Eb3 G3 Bb3 D4"),
    48: ("Cm9", "C2", "Eb3 G3 Bb3 D4"),
    49: ("Cm9", "C2", "Eb3 G3 Bb3 D4"),
}

# The voice. Each phrase: bar, beat, how strong, how far away (0 to 1), and notes with their length in beats
VOICE = [
    (7, 1, 0.70, 0.0, "Eb4:1.5 C5:2 Bb4:.5 G4:3"),
    (9, 1, 0.76, 0.0, "F4:1.5 D5:2 C5:.5 A4:3"),
    (11, 1, 0.88, 0.0, "G4:1 Eb5:3 D5:1 C5:.5 Bb4:1.5 G4:1"),
    (13, 1, 0.72, 0.0, "Ab4:1.5 G4:.5 F4:2 D4:3"),

    (16, 3, 0.50, 0.6, "Bb3:.75 F4:2 Eb4:1.5"),
    (18, 2, 0.55, 0.6, "Bb3:.75 G4:1.5 F4:2"),
    (20, 1, 0.55, 1.0, "C3:1 C4:2 A3:2"),
    (22, 1, 0.60, 1.0, "D3:1 C4:1.5 G3:2.5"),

    (24, 3, 0.55, 0.3, "D4:.5 G4:2"),
    (26, 3, 0.65, 0.2, "D4:.5 A4:1.5 G4:1 Eb5:3 D5:1 C5:12"),

    (35, 1, 0.80, 0.0, "E4:1.5 C5:2 B4:.5 G4:3"),
    (37, 1, 0.86, 0.0, "F4:1.5 D5:2 C5:.5 A4:3"),
    (39, 1, 1.00, 0.0, "G4:1 E5:3 D5:1 C5:.5 B4:1.5 G4:1"),
    (41, 1, 0.84, 0.0, "A4:1.5 C5:2.5 Ab4:4 G4:4.5"),

    # a second one below it
    (39, 1, 0.60, 0.5, "C4:1 A4:3 G4:3 D4:1 E4:4 D4:8"),

    (45, 1, 0.58, 0.4, "Eb4:1.5 C5:2.5 Bb4:3 G4:5"),
]

# Steps from a home note
FIGURE = (-5, 0, 2, 7, 4)
# The home note, how strong, and the bar and beat of each of the five. The last time it stops after three
DEEP = [
    ("Eb3", 0.76, [(2, 3), (3, 1), (4, 3), (5, 1), (6, 1)]),
    ("Eb3", 0.90, [(15, 1), (15, 3), (16, 3), (17, 1), (18, 1)]),
    ("C4", 1.15, [(31, 1), (31, 3), (32, 3), (33, 1), (34, 1)]),
    ("Eb3", 0.60, [(46, 3), (47, 1), (48, 3)]),
]

# Small glass bells: bar, then beat:note:strength
GLASS = {
    1: "3:G5:.45 4.5:D6:.35",
    3: "3:G5:.5 4.5:C6:.4",
    5: "3:C6:.5 4.5:G5:.35",
    6: "3:D6:.5 4:G5:.45",

    8: "3.5:G5:.5 4.25:D6:.5",
    10: "3.5:C6:.55 4.25:G5:.4",
    12: "4.5:Bb5:.3",
    14: "3.5:F5:.45 4.25:C6:.5",

    15: "4:Bb5:.3",
    17: "3:Db6:.4 4:F5:.35",
    18: "4:D6:.5",

    19: "1:D6:.6 2.5:C6:.45 4:Bb5:.5",
    20: "1:D6:.5 2.5:C6:.4 4:A5:.5",
    21: "1:D6:.55 2.5:C6:.4 4:Ab5:.5",
    22: "1:D6:.45 2.5:C6:.35 4:G5:.45",

    23: "1:Eb5:.6 2.5:C6:.85 4.5:Bb5:.6",
    24: "1:G5:.7",
    25: "1:F5:.65 2.5:D6:.9 4.5:C6:.6",
    26: "1:A5:.75",
    28: "3:G5:.4",
    29: "3:Eb6:.45 4:C6:.4",
    30: "2:Ab5:.4 3:C6:.5",

    32: "1:G5:.5 1.75:D6:.45",
    34: "3:G5:.5 3.75:C6:.55 4.5:D6:.4",
    36: "3.5:C6:.5 4.25:E6:.5",
    38: "3.5:E6:.5 4.25:C6:.45",
    40: "1:G5:.3",
    42: "3:D6:.45",
    43: "2:G5:.45 3:D6:.4",

    44: "3:G5:.45 4.5:D6:.4",
    46: "1:C6:.3",
    48: "1:G5:.4",
    49: "1:D6:.35",
}

# Soft rising notes, one each half beat
RISING = {
    29: "Db3 Ab3 C4 Eb4",
    30: "Db3 Ab3 C4 Eb4 F4 Ab4",
    31: "C3 G3 C4 E4 G4 C5",
    32: "A2 G3 C4 E4 G4 C5 E5",
    33: "C3 A3 C4 F4 A4 C5",
    34: "E3 C4 E4 G4 C5 E5 G5",
    35: "C3 G3 C4 E4 G4 D5",
    36: "A2 E3 C4 E4 G4 C5",
    37: "F3 C4 D4 A4 C5",
    38: "D3 A3 C4 E4 A4 C5",
    39: "F3 C4 E4 A4 C5 E5",
    40: "E3 B3 D4 G4 B4",
    41: "F3 C4 E4 A4",
    42: "F3 C4 D4 Ab4",
}

# How strong each bar is for the pad and bass, and how bright. Between the bars it moves slowly
SWELL = {1: 0.42, 3: 0.56, 5: 0.62, 7: 0.58, 11: 0.72, 14: 0.60, 15: 0.72, 17: 0.84, 18: 0.66, 19: 0.42, 21: 0.38, 22: 0.38, 23: 0.52, 27: 0.70,
         29: 0.76, 30: 0.70, 31: 1.0, 34: 0.96, 35: 0.86, 39: 1.04, 41: 0.92, 43: 0.64, 45: 0.52, 47: 0.45, 49: 0.34}

# The pulse: first bar, last bar, strength, and the beats
PULSE = [
    (1, 14, 0.75, (1, 1.45, 3, 3.45)),
    (15, 18, 0.85, (1, 1.45)),
    (23, 28, 0.70, (1, 1.45, 3, 3.45)),
    (29, 30, 0.60, (1, 3)),
    (31, 41, 0.60, (1, 1.45, 3, 3.45)),
    (42, 46, 0.55, (1, 1.45)),
    (47, 48, 0.45, (1,)),
]

# ---------------------------------------------------------------- instruments


def slow_noise(length, hertz, seed):
    """A random line that wanders around 0, mostly within -1 to 1."""
    points = np.random.default_rng(seed).standard_normal(int(length / RATE * hertz) + 6)
    place_ = np.arange(length) / RATE * hertz + 1
    points = gaussian_filter1d(points, 0.8)
    return np.interp(place_, np.arange(len(points)), points / (points.std() + 1e-9)) * 0.6


def smooth(x, seconds, step=64):
    """Rounds off the corners of a slow line."""
    few = gaussian_filter1d(x[::step], seconds * RATE / step)
    return np.interp(np.arange(len(x)), np.arange(len(few)) * step, few)


def table(strengths, size=4096):
    """One wave of a sound with these overtones. The phases are scattered, so that it has no sharp edge."""
    t = np.arange(size + 1) / size
    phases = np.random.default_rng(5).uniform(0, 2 * np.pi, len(strengths))
    wave = sum(a * np.sin(2 * np.pi * (k + 1) * t + p) for k, (a, p) in enumerate(zip(strengths, phases)))
    return wave / np.sqrt(np.mean(wave ** 2))


def read(wave, phase):
    spot = (phase % 1.0) * (len(wave) - 1)
    low = spot.astype(np.int32)
    part = spot - low
    return wave[low] * (1 - part) + wave[np.minimum(low + 1, len(wave) - 1)] * part


OVERTONES = np.arange(1, 25)
PAD_DARK = table(OVERTONES ** -1.9 * np.exp(-OVERTONES / 5))
PAD_LIGHT = table(OVERTONES ** -1.15 * np.exp(-OVERTONES / 9))
# The second to fifth overtone carry the bass where a speaker has no low end
BASS_DARK = table([0.8, 0.55, 0.28, 0.14, 0.06, 0.03])
BASS_LIGHT = table([0.6, 0.6, 0.5, 0.34, 0.22, 0.15, 0.09, 0.06, 0.03])


def held(note, seconds, rise, fall, dark, light, brightness, seed):
    """A long note of three strings that are slightly out of tune. 'seconds' is without the fall, brightness a line from 0 to 1."""
    length = int((seconds + fall) * RATE)
    own = np.random.default_rng(seed)
    out = np.zeros(length)
    bright = brightness[:length]
    bright = np.clip(np.pad(bright, (0, length - len(bright)), "edge"), 0, 1)
    for cents, share in ((-5.0, 0.5), (0.5, 1.0), (6.0, 0.45)):
        drift = cents + own.uniform(-1, 1) + 2.0 * slow_noise(length, 0.35, own.integers(1 << 30))
        phase = np.cumsum(hz(note + drift / 100)) / RATE + own.uniform()
        out += share * (read(dark, phase) * (1 - bright) + read(light, phase) * bright)
    return fade(out, rise, fall)


def line(points):
    """A slow line through the strengths given per bar, as long as the track."""
    bars = np.array(sorted(points))
    t = np.arange(int(LENGTH * RATE)) / RATE
    return np.interp(t, [at(b) for b in bars], [points[b] for b in bars])


def breath(depth):
    """Swells once in each bar and is lowest where the chord changes."""
    t = np.arange(int(LENGTH * RATE)) / RATE
    where = np.interp(t, BAR_START, np.arange(BARS + 1))
    return 1 - depth * (0.5 + 0.5 * np.cos(2 * np.pi * (where - 0.02)))


def tied(rows):
    """Joins notes that stay the same over several bars. Rows of (bar, note); gives (first bar, last bar, note)."""
    out = []
    for bar, note in rows:
        if out and out[-1][2] == note and out[-1][1] == bar - 1:
            out[-1][1] = bar
        else:
            out.append([bar, bar, note])
    return out


def pad():
    track, swell = silence(LENGTH), line(SWELL)
    bright = np.clip((swell - 0.4) * 0.9, 0, 1) * breath(0.55) + 0.04
    seed = 100
    for voice in range(5):
        rows = [(bar, chord[2].split()[voice]) for bar, chord in CHORDS.items() if len(chord[2].split()) > voice]
        for first, last, note in tied(rows):
            start = max(0.0, at(first) - 0.45)
            until = at(last + 1) - 0.25
            fall = 8.0 if last == BARS else 1.5
            seed += 1
            level = (0.9, 1.0, 0.9, 0.8, 0.6)[voice]
            rise = 3.0 if first == 1 else 1.3
            sound = held(midi(note), until - start, rise, fall, PAD_DARK, PAD_LIGHT, bright[int(start * RATE):], seed)
            place(track, sound, start, level)
    return highpass(track * swell ** 1.6 * breath(0.35), 150)


def bass():
    track, swell = silence(LENGTH), line(SWELL)
    bright = np.clip(swell * 0.8 * breath(0.4), 0, 1)
    for i, (first, last, note) in enumerate(tied([(bar, chord[1]) for bar, chord in CHORDS.items()])):
        start, until = max(0.0, at(first) - 0.1), at(last + 1) - 0.3
        fall = 7.0 if last == BARS else 0.7
        sound = held(midi(note), until - start, 2.5 if first == 1 else 0.7, fall, BASS_DARK, BASS_LIGHT, bright[int(start * RATE):], 300 + i)
        place(track, sound, start)
    return track * swell ** 1.3 * breath(0.25)


def glass(note, strength):
    """A small bell. Struck harder it has more overtones, not only more level."""
    f, seconds = float(hz(note + random.normal(0, 0.02))), 5.0
    t = np.arange(int(seconds * RATE)) / RATE
    life = 1.5 * (880 / f) ** 0.35
    knock = (0.35 + 2.1 * strength ** 1.5) * np.exp(-t / 0.35) + 0.12 * np.exp(-t / 1.5)
    body = np.sin(2 * np.pi * f * t + knock * np.sin(2 * np.pi * 3.0 * f * 1.0011 * t))
    twin = np.sin(2 * np.pi * f * 1.0017 * t + 0.4 * knock * np.sin(2 * np.pi * 2.0 * f * t))
    ring = 0.16 * strength * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t / 0.10) * (f * 5.43 < 9000)
    sound = (0.62 * body + 0.38 * twin) * np.exp(-t / life) + ring
    return fade(sound, 0.004, 0.8) * strength


def deep_bell(note, strength):
    """A large bell: strong second to fourth overtone, each dying at its own speed."""
    f, seconds = float(hz(note)), 9.0
    t = np.arange(int(seconds * RATE)) / RATE
    out = np.zeros(len(t))
    for ratio, level, life in ((0.5, 0.30, 3.2), (1, 1.0, 3.0), (2, 0.62, 2.1), (3, 0.36, 1.4), (4.02, 0.24, 1.0),
                               (5.03, 0.12, 0.7), (6.79, 0.10, 0.35), (9.2, 0.06, 0.18)):
        level *= strength ** (0.25 * ratio)
        beat = 0.22 + 0.11 * ratio  # two tones close together, so that it shimmers
        phase = random.uniform(0, 2 * np.pi)
        out += level * np.exp(-t / life) * (np.sin(2 * np.pi * (f * ratio - beat / 2) * t + phase)
                                            + 0.35 * np.sin(2 * np.pi * (f * ratio + beat / 2) * t + phase))
    return fade(out, 0.012, 2.0) * strength


def soft_pluck(note, strength):
    f = float(hz(note + random.normal(0, 0.03)))
    t = np.arange(int(2.6 * RATE)) / RATE
    sound = sum(a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * (1.3 + 1.6 * k) * (f / 400) ** 0.3)
                for k, a in ((1, 1.0), (2, 0.35 * strength), (3, 0.22 * strength), (4, 0.1 * strength)))
    return fade(sound, 0.03, 0.5) * strength


def thump(note, strength):
    """One beat of the pulse. It starts a little higher and sinks to its note."""
    t = np.arange(int(0.9 * RATE)) / RATE
    phase = 2 * np.pi * np.cumsum(hz(note) * (1 + 0.35 * np.exp(-t / 0.035))) / RATE
    sound = sum(a * np.sin(k * phase) * np.exp(-t / life) for k, a, life in
                ((1, 1.0, 0.22), (2, 0.6, 0.16), (3, 0.38 * strength, 0.11), (4, 0.32 * strength, 0.09), (6, 0.18 * strength, 0.06)))
    return fade(sound, 0.02, 0.3) * strength


def sing(bar, beat, strength, far, notes, seed):
    """One phrase of the voice, as (seconds at which it starts, sound). The pitch is one line that bends from note to note."""
    own = np.random.default_rng(seed)
    pairs = [(midi(n.split(":")[0]), float(n.split(":")[1])) for n in notes.split()]
    beats = np.cumsum([0] + [d for _, d in pairs]) + beat
    times = np.array([at(bar, b) for b in beats])
    before, after = 0.12, 0.9
    begin = times[0] - before
    length = int((times[-1] - begin + after) * RATE)
    t = np.arange(length) / RATE + begin

    pitch = np.full(length, float(pairs[0][0]))
    pitch -= (1.6 + 1.5 * far) * np.exp(-np.maximum(0, t - begin) / 0.13)  # comes up from below
    for i in range(1, len(pairs)):
        leap = pairs[i][0] - pairs[i - 1][0]
        bend = (0.050 + 0.007 * abs(leap)) * (1 + 1.2 * far)
        pitch += leap * (0.5 + 0.5 * np.tanh((t - times[i] + 0.03) / bend))
        if abs(leap) > 4:  # a little too far, and back
            pitch += 0.25 * np.sign(leap) * np.exp(-((t - times[i] - 0.16) / 0.09) ** 2)
    pitch -= (1.0 + 2.0 * far) * np.clip((t - times[-1] + 0.05) / after, 0, 1) ** 1.5  # sinks at the end
    # The vibrato comes late in each note, and is never quite even
    shake, level = np.zeros(length), np.zeros(length)
    for i in range(len(pairs)):
        here = (t >= times[i]) & (t < (times[i + 1] if i + 1 < len(pairs) else t[-1] + 1))
        age = t[here] - times[i]
        long = times[i + 1] - times[i]
        shake[here] = np.clip((age - 0.5) / 1.2, 0, 1)
        level[here] = 0.80 + 0.20 * np.sin(np.pi * np.clip(age / long, 0, 1)) + 0.035 * (pairs[i][0] - 67)
    shake, level = smooth(shake, 0.05), smooth(level, 0.07)
    speed = 4.7 + 0.35 * slow_noise(length, 0.8, own.integers(1 << 30))
    pitch += 0.15 * shake * np.sin(2 * np.pi * np.cumsum(speed) / RATE) + 0.06 * slow_noise(length, 2.5, own.integers(1 << 30))

    # From a closed to an open vowel. Loud and high notes are more open
    level = np.clip(level, 0.3, 1.3)
    open_ = np.clip(0.15 + 0.75 * (strength - 0.4) + 0.045 * (pitch - 66) + 0.15 * slow_noise(length, 0.6, own.integers(1 << 30)), 0, 1)
    f = hz(pitch)
    phase = 2 * np.pi * np.cumsum(f) / RATE
    step = 64
    f_, o_ = f[::step], open_[::step]
    formants = ((380 + 330 * o_, 170, 1.0), (850 + 350 * o_, 210, 0.35 + 0.45 * o_), (2450 + 150 * o_, 420, 0.12 + 0.20 * o_))
    spots, all_ = np.arange(len(f_)) * step, np.arange(length)
    out = np.zeros(length)
    for k in range(1, 15):
        tone = k * f_
        shape = 0.10 + sum(g * np.exp(-((tone - c) / w) ** 2 / 2) for c, w, g in formants)
        strong = k ** -0.6 * shape * (1.5 if k == 1 else 1.0) * np.clip((9000 - tone) / 3000, 0, 1)
        sway = 0.010 * np.sin(2 * np.pi * 0.31 * k * (t - begin))
        out += np.interp(all_, spots, strong) * np.sin(k * phase + k * sway)
    air = bandpass(own.standard_normal(length), 500, 2600, 1)
    out += air * 0.022 * (1 + open_)
    shape = np.clip((t - begin) / (0.28 + 0.25 * far), 0, 1)
    shape = np.sin(shape * np.pi / 2) ** 2 * np.cos(np.clip((t - times[-1] + 0.35) / (after + 0.35), 0, 1) * np.pi / 2) ** 2
    if times[-1] - times[-2] > 6:  # nobody has that much air
        shape *= 1 - 0.55 * np.clip((t - times[-2] - 1.5) / (times[-1] - times[-2] - 1.5), 0, 1)
    return begin, out * shape * level * strength


def echo(x, seconds, again, dark, times=8):
    """Each repeat is softer and darker than the one before."""
    out, now, shift = np.zeros(len(x)), x, int(seconds * RATE)
    for _ in range(times):
        now = lowpass(np.concatenate([np.zeros(shift), now[:-shift]]), dark, 1) * again
        out += now
    return out


# ---------------------------------------------------------------- the track


def late(amount=0.018):
    """Nobody plays exactly on time."""
    return float(np.clip(random.normal(0, amount), -2 * amount, 2 * amount))


def stems():
    """Every instrument alone, with its echo and at its level in the mix."""
    beat = 60 / BPM
    out = {}

    dry = pad()
    out["pad"] = 0.034 * (lowpass(dry, 3200) + 0.55 * room(dry, 5.0, 2500, 0.03, 11))
    out["bass"] = 0.078 * bass()

    dry = silence(LENGTH)
    for home, strength, spots in DEEP:
        for i, (step, (bar, b)) in enumerate(zip(FIGURE, spots)):
            hard = strength * (0.86, 0.95, 0.88, 1.0, 0.92)[i]
            place(dry, deep_bell(midi(home) + step, hard), at(bar, b) + late())
            if midi(home) >= 60:  # the same an octave below, so that it stays a large bell
                place(dry, deep_bell(midi(home) + step - 12, hard * 0.8), at(bar, b) + late(), 0.6)
    dry = lowpass(dry, 3800)
    out["deep bells"] = 0.085 * (dry + 0.45 * echo(dry, 1.5 * beat, 0.5, 900, 5) + 0.7 * room(dry, 6.0, 2500, 0.04, 12))

    dry = silence(LENGTH)
    for bar, row in GLASS.items():
        for item in row.split():
            b, note, strength = item.split(":")
            place(dry, glass(midi(note), float(strength) * random.uniform(0.93, 1.05)), at(bar, float(b)) + late())
            if 23 <= bar <= 26:  # with more body where it has the tune
                place(dry, glass(midi(note) - 12, float(strength) * 0.7), at(bar, float(b)) + late(0.01), 0.6)
    dry = lowpass(dry, 6500)
    out["glass"] = 0.18 * (dry + 0.9 * echo(dry, 0.75 * beat, 0.62, 1900, 9) + 0.8 * room(dry, 5.0, 4000, 0.03, 13))

    dry = silence(LENGTH)
    for bar, row in RISING.items():
        for i, note in enumerate(row.split()):
            strength = (0.5 + 0.05 * i) * random.uniform(0.85, 1.1) * (0.6 if bar < 31 or bar > 41 else 1.0)
            place(dry, soft_pluck(midi(note), strength), at(bar, 1 + i / 2) + late(0.022))
    out["rising"] = 0.060 * (dry + 0.5 * echo(dry, 0.75 * beat, 0.5, 1500, 5) + 0.9 * room(dry, 5.0, 3000, 0.03, 14))

    dry = silence(LENGTH)
    for first, last, strength, beats in PULSE:
        for bar in range(first, last + 1):
            for i, b in enumerate(beats):
                note = midi(CHORDS[bar][1])
                note += 12 if note < 33 else 0
                grow = min(1.0, 0.1 + 0.18 * bar)
                place(dry, thump(note, strength * grow * (1.0, 0.6, 0.85, 0.5)[i] * random.uniform(0.94, 1.05)), at(bar, b) + late(0.01))
    out["pulse"] = 0.26 * (dry + 0.25 * room(dry, 3.0, 900, 0.03, 15))

    near, distant = silence(LENGTH), silence(LENGTH)
    for i, (bar, b, strength, far, notes) in enumerate(VOICE):
        begin, sound = sing(bar, b, strength, far, notes, 500 + i)
        place(near, sound, begin, 1 - 0.6 * far)
        place(distant, sound, begin, 0.35 + 0.65 * far)
    wet = room(distant, 5.5, 3000, 0.05, 16) + 0.5 * echo(distant, 1.5 * beat, 0.42, 1400, 4)
    out["voice"] = 0.088 * (near + 1.0 * wet)

    noise = np.random.default_rng(9).standard_normal(len(dry))
    move = [0.55 + 0.45 * slow_noise(len(dry), 0.11, s) for s in (21, 22)]
    water = bandpass(noise, 180, 500, 1) * np.clip(move[0], 0.05, 2) + 0.5 * bandpass(noise, 700, 1800, 1) * np.clip(move[1], 0.05, 2)
    out["water"] = 0.006 * water

    end = np.cos(np.clip((np.arange(len(dry)) / RATE - (LENGTH - 5.0)) / 4.9, 0, 1) * np.pi / 2)
    begin = np.clip(np.arange(len(dry)) / RATE / 2.0, 0, 1)
    return {name: x * end * (begin if name in ("pad", "bass", "water") else 1) for name, x in out.items()}


if __name__ == "__main__":
    studio.finish("fathom", sum(stems().values()))
