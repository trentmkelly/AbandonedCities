"""terminus: an electric piano, a small round lead, a round bass, and wheels over rail joints. F major, 92 bpm, light swing.

    python3 music/terminus.py          # the whole track
    python3 music/terminus.py notes    # only prints every bar with its chords, and where notes rub against each other

All sounds are computed here.
"""
import sys

import numpy as np
from scipy import signal
from scipy.interpolate import CubicSpline

import studio
from studio import RATE, bandpass, fade, highpass, hz, lowpass, place, room, silence

BPM = 92
SWING = 0.56       # where the second eighth of a beat falls; 0.5 would be straight
LENGTH = 169.0     # seconds
SLOW = 52 * 4      # the beat at which the train begins to brake
WAY = 15           # beats it still covers until it stands
random = np.random.default_rng(1947)

# ---- notes ----------------------------------------------------------------------------------------------------------

FIGURE = [-5, 0, 2, 7, 4]  # steps from the home note
HOME = 77                  # F5

# The electric piano: the notes of the right hand, low to high. The bass has the root.
CHORDS = {
    "F69":    "A3 C4 D4 G4",
    "Fmaj9":  "A3 C4 E4 G4",
    "F/A":    "F3 A3 C4 E4",
    "Am7":    "G3 C4 E4 G4",
    "Bbmaj9": "A3 C4 D4 F4",
    "Bb9low": "F3 A3 C4 D4",
    "Bbm6":   "G3 Bb3 Db4 F4",
    "D9sus":  "A3 C4 E4 G4",
    "D7b9":   "A3 C4 Eb4 F#4",
    "Gm7":    "G3 Bb3 D4 F4",
    "C9sus":  "Bb3 D4 F4 G4",
    "C9":     "Bb3 D4 E4 G4",
    "Dm7":    "F3 A3 C4 D4",
    "G13":    "F3 A3 B3 E4",
    "Dbmaj9": "F3 Ab3 C4 Eb4",
    "Cm7":    "G3 Bb3 C4 Eb4",
    "Bbm7":   "Ab3 Bb3 Db4 F4",
    "Eb9sus": "Bb3 Db4 F4 Ab4",
    "Abmaj9": "G3 Bb3 C4 Eb4",
    "Fend":   "F3 C4 G4",
}

# How the chords are struck: beat, which notes (from, to), length, strength
STRIKES = {
    "hold":  [(0, 0, 4, 3.9, .56)],
    "push":  [(0, 0, 4, 1.45, .60), (1.5, 1, 4, 1.3, .42), (3, 1, 4, .95, .46)],
    "late":  [(0, 0, 4, 2.4, .58), (2.5, 1, 4, 1.45, .46)],
    "roll":  [(0, 0, 2, 3.9, .55), (.5, 2, 3, 3.4, .42), (1, 3, 4, 2.9, .48), (2.5, 1, 3, 1.4, .38), (3, 3, 4, .95, .42)],
    "two":   [(0, 0, 4, 1.9, .56), (2, 0, 4, 1.9, .52)],
    "twos":  [(0, 0, 4, 1.45, .58), (1.5, 1, 4, .5, .38), (2, 0, 4, 1.45, .54), (3.5, 2, 4, .45, .38)],
}

# One line per bar: chords (half a bar each if there are two) | strikes | bass | lead. Notes are written name:beats, - is a rest.
# A note may last into the next bar, which then begins with = and the beats that are left of it.
SONG = """
approach
-              |      | -:4                          | -:4
-              |      | -:4                          | -:4
-              |      | -:4                          | -:4
-              |      | -:4                          | -:4
intro
Bbmaj9         | hold | -:4                          | -:4
Am7            | roll | -:4                          | -:4
Gm7            | late | G2:3.5 F2:.5                 | -:4
C9sus C9       | two  | C2:2.5 C2:.5 E2:1            | -:4
A
F69            | late | F2:2 -:.5 C2:.5 F2:1         | C5:.5 F5:.5 G5:1.5 F5:.5 G5:.5 A5:2
Am7            | push | A1:2 -:.5 E2:.5 A2:1         | =:1.5 G5:.5 E5:1.7 -:.3
Bbmaj9         | late | Bb1:2 -:.5 F2:.5 Bb2:1       | C5:.5 F5:.5 G5:1.5 F5:.5 D5:.5 C5:1.5
Bbm6           | hold | Bb1:2 -:.5 F2:.5 Bb1:1       | =:1 Db5:.5 F5:.5 G5:1.7 -:.3
Am7            | late | A1:2 -:.5 E2:.5 A2:1         | C5:.5 E5:.5 G5:1.5 A5:.5 C6:.5 A5:2
D9sus D7b9     | two  | D2:2 D2:1 F#2:1              | =:1.5 G5:.5 F#5:1.5 D5:.5
Gm7            | push | G2:2 -:.5 D2:.5 G2:1         | F5:1 D5:.5 Bb4:.5 C5:.5 D5:1.5
C9sus          | roll | C2:2 -:.5 G2:.5 C2:1         | =:.5 C5:2.5 -:1
A2
F69            | push | F2:1.5 F2:.5 -:.5 C2:.5 F2:1 | C5:.5 F5:.5 G5:1.5 F5:.5 G5:.5 A5:2
Am7            | late | A1:1.5 A1:.5 -:.5 E2:.5 A2:1 | =:1.5 G5:.5 E5:1 G5:.5 E5:.5
Bbmaj9         | push | Bb1:1.5 Bb1:.5 -:.5 F2:.5 A2:1 | D5:.5 F5:.5 G5:1.5 F5:.5 D5:.5 C5:1.5
Bbm6           | roll | Bb1:1.5 Bb1:.5 -:.5 F2:.5 Bb1:1 | =:1 Db5:.5 F5:.5 G5:1.7 -:.3
Am7            | push | A1:1.5 A1:.5 -:.5 E2:.5 A2:1 | C5:.5 E5:.5 G5:1.5 A5:.5 C6:.5 A5:2
D9sus D7b9     | twos | D2:1.5 D2:.5 D2:1 F#2:1      | =:1.5 G5:.5 F#5:1.5 D5:.5
Gm7 C9sus      | twos | G2:1.5 G2:.5 C2:1.5 G2:.5    | F5:1 D5:.5 Bb4:.5 C5:.5 D5:.5 F5:.5 G5:.5
F69            | late | F2:2.5 C2:.5 E2:1            | F5:3 -:1
B
Dm7            | late | D2:1.5 D2:.5 A2:1 D2:1       | A5:2 F5:1 E5:1
G13            | push | G2:1.5 G2:.5 D2:1 B1:1       | E5:2.5 -:.5 D5:.5 E5:.5
Bb9low         | late | Bb1:1.5 Bb1:.5 F2:1 Bb1:1    | F5:2 D5:1 C5:1
F/A            | push | A1:1.5 A1:.5 C2:1 F2:1       | C5:2.5 -:.5 C5:.5 D5:.5
Gm7            | late | G2:1.5 G2:.5 D2:1 G2:1       | D5:1.5 F5:.5 A5:1.5 Bb5:.5
Am7            | push | A1:1.5 A1:.5 E2:1 A2:1       | C6:2 G5:1.5 A5:.5
Bbmaj9         | late | Bb1:1.5 Bb1:.5 F2:1 Bb1:1    | D6:1.5 C6:.5 A5:1 F5:1
C9sus C9       | two  | C2:2.5 C2:.5 E2:1            | G5:3 -:1
half
F69            | roll | F2:4                         | C5:.5 F5:.5 G5:1.5 F5:.5 G5:.5 A5:2
Am7            | roll | A1:4                         | =:1.5 G5:.5 E5:1.7 -:.3
Bbmaj9         | roll | Bb1:4                        | C5:.5 F5:.5 G5:1.5 F5:.5 D5:.5 C5:1.5
Bbm6           | hold | Bb1:3 C2:1                   | =:1 Db5:.5 F5:.5 G5:1.7 -:.3
bridge
Dbmaj9         | hold | Db2:4                        | C5:2 F5:2
Dbmaj9         | roll | Db2:3 Ab1:1                  | G5:3.5 -:.5
Cm7            | hold | C2:4                         | Eb5:2 D5:2
Cm7            | roll | C2:3 G2:1                    | Bb4:3.5 -:.5
Bbm7           | late | Bb1:3 F2:1                   | C5:1 Db5:1 F5:2
Eb9sus         | late | Eb2:3 Bb1:1                  | F5:1.5 Ab5:.5 Bb5:2
Abmaj9         | push | Ab1:2 Eb2:1 Ab2:1            | C6:2 Bb5:1 G5:1
C9sus C9       | two  | C2:2 C2:1 E2:1               | F5:1 G5:2.5 -:.5
last
F69            | push | F2:1.5 F2:.5 -:.5 C2:.5 F2:1 | C5:.5 F5:.5 G5:1.5 F5:.5 G5:.5 A5:2
Am7            | late | A1:1.5 A1:.5 -:.5 E2:.5 A2:1 | =:1.5 G5:.5 E5:1.7 -:.3
Bbmaj9         | push | Bb1:1.5 Bb1:.5 -:.5 F2:.5 A2:1 | C5:.5 F5:.5 G5:1.5 F5:.5 D5:.5 C5:1.5
Bbm6           | roll | Bb1:1.5 Bb1:.5 -:.5 F2:.5 Bb1:1 | =:1 Db5:.5 F5:.5 G5:1.7 -:.3
Am7            | push | A1:1.5 A1:.5 -:.5 E2:.5 A2:1 | C5:.5 E5:.5 G5:1.5 A5:.5 C6:.5 D6:2
D9sus D7b9     | twos | D2:1.5 D2:.5 D2:1 F#2:1      | =:1 C6:.5 A5:.5 F#5:1.5 D5:.5
Gm7 C9sus      | twos | G2:1.5 G2:.5 C2:1.5 G2:.5    | F5:1 D5:.5 Bb4:.5 C5:.5 D5:.5 F5:.5 G5:.5
F69            | late | F2:3 C2:1                    | F5:3 -:1
braking
Bbmaj9         | late | Bb1:3.5 -:.5                 | C5:.5 F5:.5 G5:2.7 -:.3
Bbm6           | hold | Bb1:3.5 -:.5                 | C5:.5 F5:.5 G5:1 F5:1 Db5:1
C9sus          | hold | C2:4                         | C5:3.5 -:.5
"""

# Glass notes that answer the lead while it holds a note: bar, beat, note
GLASS = [
    (5, 2.5, "E5"), (5, 3, "G5"), (7, 1, "C5"), (7, 1.5, "D5"), (7, 2, "G5"),
    (23, 1.5, "A5"), (23, 2, "C6"), (23, 2.5, "D6"), (23, 3, "G6"),
    (31, 1.5, "D6"), (31, 2, "E6"), (31, 2.5, "D6"), (31, 3, "Bb5"),
    (37, 1.5, "C6"), (37, 2, "Eb6"), (37, 3, "F6"), (39, 1.5, "G5"), (39, 2, "D6"), (39, 3, "Eb6"),
    (45, 2.5, "C6"), (45, 3, "E6"), (45, 3.5, "G6"), (47, 2.5, "F6"), (47, 3, "Db6"), (47, 3.5, "C6"),
    (49, 2.5, "A5"), (49, 3, "C6"), (51, 1.5, "A5"), (51, 2, "C6"), (51, 2.5, "D6"), (51, 3, "G6"),
]

# How loud and how near things are in each section
LEVELS = {  # section: piano, lead, wheels, tick, pad, bass
    "approach": (0, 0, .55, 0, 0, 0),
    "intro":    (.82, 0, .70, .5, 0, .70),
    "A":        (.84, .74, .78, .75, 0, .80),
    "A2":       (.92, .82, .90, .95, .35, .92),
    "B":        (1.0, .94, 1.0, 1.0, .80, 1.0),
    "half":     (.72, 0, 0, 0, 0, .55),
    "bridge":   (.84, .74, .55, .35, 1.0, .85),
    "last":     (1.08, 1.0, 1.0, 1.1, .85, 1.05),
    "braking":  (.84, .72, .95, 0, .35, .65),
}


def midi(name):
    step = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]]
    return 12 * (int(name[-1]) + 1) + step + name.count("#") - name.count("b")


def read_song():
    """The table above as lists: bars (section, first beat), chords, bass and lead as (beat, length, note, bar)."""
    bars, chords, bass, lead = [], [], [], []
    section = None
    for line in SONG.strip().splitlines():
        if "|" not in line:
            section = line.strip()
            continue
        names, strikes, low, high = (part.strip() for part in line.split("|"))
        bar, start = len(bars), 4 * len(bars)
        bars.append((section, start))
        names = [] if names == "-" else names.split()
        for i, name in enumerate(names):
            chords.append((start + i * 4 / len(names), 4 / len(names), name, strikes, bar))
        for voice, text in ((bass, low), (lead, high)):
            beat = start
            for word in text.split():
                name, beats = word.split(":")
                # "=" carries on the note of the bar before, which was written longer than the bar
                if name not in "-=":
                    voice.append((beat, float(beats), midi(name), bar))
                beat += float(beats)
            assert beat - start in (4, 4.5, 5, 5.5), line
    # A note tied over is written at its full length where it begins, so shorten it to where the next one begins
    for voice in (bass, lead):
        for i in range(len(voice) - 1):
            beat, beats, note, bar = voice[i]
            voice[i] = (beat, min(beats, voice[i + 1][0] - beat), note, bar)
    return bars, chords, bass, lead


BARS, CHORD_LINE, BASS, LEAD = read_song()


def seconds(beat):
    """When a beat falls. From SLOW on the beats are the way of a braking train."""
    beat = np.asarray(beat, dtype=float)
    whole = np.floor(beat)
    part = beat - whole
    beat = whole + np.where(part < .5, part * 2 * SWING, SWING + (part - .5) * 2 * (1 - SWING))
    braking = 2 * WAY * (1 - np.sqrt(np.clip(1 - (beat - SLOW) / WAY, 0, 1)))
    return (np.minimum(beat, SLOW) + np.where(beat > SLOW, braking, 0)) * 60 / BPM


STOP = float(seconds(SLOW + WAY))


def level(voice, bar):
    return LEVELS[BARS[bar][0]][voice]


def curve(points):
    """A smooth line through (second, value), for the whole track."""
    x, y = zip(*points)
    steps = np.arange(0, LENGTH + .1, .1)
    rough = np.interp(steps, x, y)
    smooth = np.convolve(np.pad(rough, 8, mode="edge"), np.hanning(17) / np.hanning(17).sum(), "valid")
    return np.interp(np.arange(len(silence(LENGTH))) / RATE, steps, smooth)


def wander(speed, seed):
    """Slow random movement between about -1 and 1."""
    own = np.random.default_rng(seed)
    steps = np.arange(0, LENGTH + 2 / speed, 1 / speed)
    fine = np.arange(0, LENGTH, .05 / speed)
    return np.interp(np.arange(len(silence(LENGTH))) / RATE, fine, CubicSpline(steps, own.uniform(-1, 1, len(steps)))(fine))


# ---- instruments ----------------------------------------------------------------------------------------------------

def worn_time():
    """Time as a tired tape sees it. Pitches drift with it by a few hundredths of a semitone."""
    t = np.arange(len(silence(LENGTH))) / RATE
    cents = 2.5 * np.sin(2 * np.pi * .55 * t) + 3.5 * wander(.7, 5) + 1.0 * wander(5, 6)
    return np.cumsum(2 ** (cents / 1200)) / RATE


def tine(note, length, strength, warped, start, ring=1.0):
    """One note of the electric piano: a struck rod in front of a pickup. Struck harder it is brighter, not only louder."""
    n = int((length + .9) * RATE)
    first = int(start * RATE)
    t = np.arange(n) / RATE
    w = warped[first:first + n]
    t = t[:len(w)]
    w = w - w[0]
    f = float(hz(note + random.normal(0, .02)))
    phase = 2 * np.pi * f * w
    bright = (.45 + 2.3 * strength ** 1.5) * (1.3 if note < 60 else 1.0)
    index = bright * (.72 * np.exp(-t / .35) + .28 * np.exp(-t / 1.6))
    body = np.sin(phase + index * np.sin(phase + .4)) + .55 * np.sin(phase * 1.0013 + .5 * index * np.sin(2 * phase))
    bell = np.sin(6.27 * phase) * np.exp(-t / .045) * .10 * strength + np.sin(3.01 * phase) * np.exp(-t / .16) * .05
    life = ring * 2.6 * (220 / f) ** .45
    sound = (body / 1.55 * (.38 * np.exp(-t / .28) + .62 * np.exp(-t / life)) + bell) * (1 - np.exp(-t / .0025))
    sound *= np.where(t > length, np.exp(-np.maximum(t - length, 0) / .11), 1)
    return fade(sound, 0, .05) * strength ** 1.15


def electric_piano(warped):
    track = silence(LENGTH)
    for begin, beats, name, strikes, bar in CHORD_LINE:
        notes = [midi(x) for x in CHORDS[name].split()]
        for at, low, high, long, strength in STRIKES[strikes]:
            if beats < 4 and not begin % 4 <= at < begin % 4 + beats:
                continue
            beat = begin - begin % 4 + at
            strength = strength * level(0, bar) * random.uniform(.93, 1.05)
            start = seconds(beat) + random.normal(.004, .004)
            length = seconds(min(beat + long, begin + beats - .05)) - seconds(beat) if bar < len(BARS) - 1 else 9
            for i, note in enumerate(notes[low:high]):
                # The top note leads a little, the inner ones stay back
                own = strength * (1.08 if low + i == 3 else .92 if low + i else .98) * random.uniform(.95, 1.05)
                place(track, tine(note, length, own, warped, start + i * .009, 1.8 if length == 9 else 1), start + i * .009)
    # In this section the piano has the tune as well
    for beat, beats, note, bar in LEAD:
        if BARS[bar][0] == "half":
            start = float(seconds(beat)) + random.normal(.008, .005)
            length = float(seconds(beat + beats)) - start + .06
            place(track, tine(note, length, (.56 + .05 * (beat % 1 == 0)) * random.uniform(.94, 1.06), warped, start), start)
    start = STOP + 1.5 + 4 * .74
    for i, note in enumerate(CHORDS["Fend"].split()):
        place(track, tine(midi(note), LENGTH - start, .50 - .02 * i, warped, start + .05 * i, 1.8), start + .05 * i)
    t = np.arange(len(track)) / RATE
    track = np.tanh(track * .9 + .22) - np.tanh(.22)  # the pickup sits a little off the middle, which adds the octave
    track *= 1 - .11 * (1 + np.sin(2 * np.pi * 4.3 * t + .8 * wander(.3, 8)))
    return highpass(lowpass(track, 2900), 130, 1)


def small_lead(warped):
    """The tune. One voice that slides from note to note, with a vibrato that comes late on long notes."""
    n = len(silence(LENGTH))
    t = np.arange(n) / RATE
    pitch, loud, bright, shake = (np.zeros(n) for _ in range(4))
    last = LEAD[0][2]
    for i, (beat, beats, note, bar) in enumerate(LEAD):
        start = float(seconds(beat)) + random.normal(.006, .005)
        end = float(seconds(beat + beats))
        nexts = float(seconds(LEAD[i + 1][0])) if i + 1 < len(LEAD) else LENGTH
        a, b = int(start * RATE), min(n, int(nexts * RATE) + 2000)
        own = t[a:b] - start
        new = i == 0 or LEAD[i - 1][0] + LEAD[i - 1][1] < beat - .01
        pitch[a:b] = note + (0 if new else (last - note)) * np.exp(-own / .016)
        # Notes on the beat and long ones are a little stronger, and low ones, which the piano would cover
        accent = .80 + .06 * (beat % 1 == 0) + .07 * min(beats, 2) / 2 + .025 * max(0, 76 - note) + random.normal(0, .02)
        accent *= level(1, bar)
        rise = 1 - np.exp(-own / (.020 if new else .012))
        swell = .80 + .20 * np.exp(-own / .5)
        loud[a:b] = accent * rise * swell * np.where(own > end - start, np.exp(-np.maximum(own - end + start, 0) / .09), 1)
        bright[a:b] = accent * (.55 + .75 * np.exp(-own / .22))
        shake[a:b] = np.clip((own - .45) / .6, 0, 1)
        last = note
    # Short smoothing takes the corners out of where notes meet
    small = np.hanning(int(.012 * RATE))
    loud = signal.fftconvolve(loud, small / small.sum(), "same").clip(0)
    bright = signal.fftconvolve(bright, small / small.sum(), "same").clip(.05)
    shake = signal.fftconvolve(shake, small / small.sum(), "same")
    drift = np.gradient(warped) * RATE
    pitch = np.where(pitch > 0, pitch, LEAD[0][2])
    pitch += .13 * shake * np.sin(2 * np.pi * 4.9 * t + .7 * wander(.5, 11))
    sound = np.zeros(n)
    # The second oscillator is much softer: two equal ones would cancel each other out every few moments
    for side, share in ((0, .84), (.045, .16)):
        phase = 2 * np.pi * np.cumsum(hz(pitch + side + .015 * wander(.8, 12 + int(side > 0))) * drift) / RATE
        for k, part in ((1, 1), (2, .36), (3, .26), (4, .09), (5, .08), (7, .025)):
            sound += share * part * np.sin(k * phase + .3 * k) * bright ** (.55 * (k - 1))
    breath = bandpass(random.standard_normal(n), 900, 3500) * .012
    return lowpass((sound + breath) * loud, 4200)


def round_bass():
    track = silence(LENGTH)
    for beat, beats, note, bar in BASS:
        start = float(seconds(beat)) + random.normal(.003, .003)
        length = float(seconds(beat + beats)) - float(seconds(beat)) - .03
        t = np.arange(int((length + .35) * RATE)) / RATE
        strength = (.95 if beat % 4 == 0 else .74) * random.uniform(.94, 1.04) * level(5, bar)
        f = float(hz(note))
        phase = 2 * np.pi * f * (t + .0012 * (1 - np.exp(-t / .02)))
        # The second and third partial are what small speakers can play of it
        sound = np.sin(phase) * (.75 + .25 * np.exp(-t / .4)) + .62 * strength * np.sin(2 * phase + .5) * np.exp(-t / .7)
        sound += .36 * strength * np.sin(3 * phase + 1) * np.exp(-t / .35) + .08 * strength * np.sin(4 * phase) * np.exp(-t / .15)
        sound *= (1 - np.exp(-t / .006)) * np.exp(-t / 2.4) * np.where(t > length, np.exp(-np.maximum(t - length, 0) / .05), 1)
        place(track, fade(sound, 0, .04), start, strength)
    return lowpass(np.tanh(track * .9), 1100)


def glass(note, strength, life=1.3):
    """A small soft bell."""
    t = np.arange(int(life * 4 * RATE)) / RATE
    f = float(hz(note + random.normal(0, .015)))
    sound = np.zeros(len(t))
    for ratio, part, short in ((1, 1, 1), (1.0015, .5, .9), (2.0, .16, .5), (3.02, .14 * strength, .22), (5.1, .06 * strength, .08)):
        sound += part * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / (life * short))
    return fade(sound * (1 - np.exp(-t / .004)), 0, .2) * strength


def glass_notes():
    track = silence(LENGTH)
    for bar, beat, note in GLASS:
        place(track, glass(midi(note), random.uniform(.42, .56)), float(seconds(4 * bar + beat)) + random.normal(.004, .004))
    return track


def chime(start, gap, strength):
    """FIGURE on the loudspeakers of the station."""
    track = silence(LENGTH)
    even = (1.55, 1.6, .95, .78, .92)  # the echo carries some notes better than others
    for i, step in enumerate(FIGURE):
        t = np.arange(int(4.5 * RATE)) / RATE
        f = float(hz(HOME + step))
        sound = np.zeros(len(t))
        for ratio, part, life in ((1, 1, 1.15), (1.002, .35, .9), (2.003, .34, .6), (2.99, .20, .32), (4.1, .09, .14), (.5, .12, .7)):
            sound += part * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / life)
        sound *= 1 - np.exp(-t / .003)
        place(track, fade(sound, 0, .3), start + i * gap, strength * even[i])
    return highpass(lowpass(track, 3800), 350, 1)


def tiles(x):
    """The echo of a big tiled room: a few clear answers of the far walls, then a long tail."""
    near = np.zeros(len(x))
    for late, part in ((.061, .5), (.097, -.4), (.143, .33), (.211, .26), (.307, -.2)):
        d = int(late * RATE)
        near[d:] += part * x[:-d]
    return .55 * lowpass(near, 3000) + .8 * room(x + .5 * near, 3.6, 5200, .035, seed=4)


def pad():
    """Held notes far behind the piano, always the upper three of the chord."""
    track = silence(LENGTH)
    for begin, beats, name, _, bar in CHORD_LINE:
        strength = level(4, bar)
        if not strength:
            continue
        start, end = float(seconds(begin)), float(seconds(begin + beats))
        t = np.arange(int((end - start + 1.1) * RATE)) / RATE
        shape = np.clip(t / .7, 0, 1) ** 1.5 * np.where(t > end - start, np.cos(np.clip((t - end + start) / 1.1, 0, 1) * np.pi / 2) ** 2, 1)
        sound = np.zeros(len(t))
        for word in CHORDS[name].split()[1:]:
            for off in (-.06, .0, .07):
                phase = 2 * np.pi * float(hz(midi(word) + off)) * t + random.uniform(0, 6.28)
                for k in range(1, 7):
                    sound += np.sin(k * phase) / k ** 1.9
        place(track, sound * shape, start, strength)
    return lowpass(highpass(track, 220, 1), 1500)


def axle(heavy):
    """One wheel over a joint in the rail: a dull knock with a little iron in it."""
    t = np.arange(int(.38 * RATE)) / RATE
    noise = random.standard_normal(len(t))
    low = np.sin(2 * np.pi * (64 * t + 34 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .070)
    wood = bandpass(noise, 170, 520) * np.exp(-t / .045) * 1.5
    iron = bandpass(noise, 900, 2400) * np.exp(-t / .022) * .55
    for f, part in ((311, .10), (523, .07), (787, .05)):
        iron += part * np.sin(2 * np.pi * f * random.uniform(.985, 1.015) * t) * np.exp(-t / .06)
    sound = (.45 * low + wood * (1 if heavy else .8) + iron * (1 if heavy else 1.15)) * (1 - np.exp(-t / .003))
    return fade(sound, 0, .08) * (1 if heavy else .62)


def wheels():
    track = silence(LENGTH)
    for beat in range(0, SLOW + WAY, 2):
        strength = level(2, min(beat // 4, len(BARS) - 1))
        if beat >= SLOW:
            strength *= max(.25, 1 - (beat - SLOW) / WAY) ** .5
        if beat % 4 == 2:
            strength *= .86
        for off, heavy in ((-.5, False), (0, True)):
            if strength and beat + off >= 0:
                place(track, axle(heavy), float(seconds(beat + off)) + random.normal(0, .003), strength * random.uniform(.88, 1.08))
    return track


def ticks():
    """A muted tick between the beats, and soft air on the second and fourth."""
    track = silence(LENGTH)
    for bar, (_, start) in enumerate(BARS):
        strength = level(3, bar)
        if not strength:
            continue
        for half in range(8):
            if half % 2 == 0 and half not in (2, 6):
                continue
            t = np.arange(int(.09 * RATE)) / RATE
            noise = random.standard_normal(len(t))
            tick = bandpass(noise, 2200, 5200) * np.exp(-t / .011) + .25 * np.sin(2 * np.pi * 1650 * t) * np.exp(-t / .008)
            place(track, tick * (1 - np.exp(-t / .0015)), float(seconds(start + half / 2)) + random.normal(.002, .003),
                  strength * (.5 if half % 2 else .34) * random.uniform(.7, 1.1))
        for beat in (1, 3):
            t = np.arange(int(.42 * RATE)) / RATE
            shape = np.sin(np.pi * np.clip(t / .06, 0, 1) / 2) ** 2 * np.exp(-np.maximum(t - .03, 0) / .075)
            air = bandpass(random.standard_normal(len(t)), 900, 4200, 1) * shape
            place(track, fade(air, 0, .05), float(seconds(start + beat)) - .018, strength * .22 * random.uniform(.85, 1.1))
    return lowpass(track, 6000)


def rumble():
    """The train from outside or inside, and the brakes at the end."""
    n = len(silence(LENGTH))
    noise = random.standard_normal(n)
    at = lambda bar: float(seconds(4 * bar))
    low = bandpass(noise, 45, 130) * (1 + .35 * wander(1.3, 21))
    middle = bandpass(noise, 130, 420, 1) * (1 + .3 * wander(2.1, 22))
    high = bandpass(noise, 420, 1500, 1)
    loud = curve([(0, 0), (2, .25), (at(3), .9), (at(4), 1.0), (at(7), .55), (at(8), .34), (at(24), .34), (at(26), .42), (at(31), .42), (at(32), .16),
                  (at(35), .2), (at(36.5), .85), (at(41), .8), (at(44), .4), (at(52), .4), (STOP - 12, .6), (STOP - 9, 1.3), (STOP - 3, .8), (STOP, 0), (LENGTH, 0)])
    near = curve([(0, 0), (at(2), .15), (at(4), .7), (at(8), .4), (at(36), .4), (at(37), .9), (at(43), .5), (STOP - 7, .5), (STOP - 1, .1), (LENGTH, 0)])
    train = lowpass(loud * (low * .9 + middle * .8 * (.3 + near) + high * .30 * near ** 1.5), 1600)
    # The brakes: a thin, soft whistle that sinks, and the air that is let go once the train stands
    t = np.arange(n) / RATE
    grip = curve([(0, 0), (STOP - 7, 0), (STOP - 3.5, 1), (STOP - .8, .7), (STOP, 0), (LENGTH, 0)])
    sink = 1240 - 193 * np.clip((t - STOP + 7) / 7, 0, 1) ** 2
    whistle = np.sin(2 * np.pi * np.cumsum(sink * (1 + .0016 * wander(9, 23))) / RATE) * (.6 + .4 * wander(6, 24)) * grip * .010
    own = np.maximum(t - STOP - .15, 0)
    sigh = bandpass(random.standard_normal(n), 700, 3600, 1) * (1 - np.exp(-own / .05)) * np.exp(-own / .32) * (own > 0) * .16
    return train, whistle + sigh


def still_room():
    """What is left when nothing moves: air in a shaft."""
    n = len(silence(LENGTH))
    air = bandpass(random.standard_normal(n), 90, 380, 1) + .25 * bandpass(random.standard_normal(n), 500, 1400, 1)
    return air * (1 + .3 * wander(.5, 31)) * curve([(0, .2), (2, 1), (15, .6), (25, .2), (STOP - 8, .2), (STOP, 1), (LENGTH - 7, .8), (LENGTH, 0)])


# ---- mix ------------------------------------------------------------------------------------------------------------

def echo(x, beats=.75, times=4, back=.42, cutoff=1900):
    """A tape echo that gets darker each time."""
    d = int(beats * 60 / BPM * RATE)
    out = np.zeros(len(x))
    again = x
    for _ in range(times):
        again = back * highpass(lowpass(np.concatenate([np.zeros(d), again[:-d]]), cutoff, 1), 250, 1)
        out += again
    return out


def voices():
    """Every voice with its echo, at the level it has in the mix."""
    warped = worn_time()
    piano, lead, bells = electric_piano(warped), small_lead(warped), glass_notes()
    bell = chime(float(seconds(6)), 60 / BPM, .8) + chime(STOP + 1.5, .74, .72)
    knocks = wheels()
    near = curve([(0, 0), (6, .12), (float(seconds(16)), .7), (float(seconds(32)), 1), (STOP - 4, 1), (STOP, .8), (LENGTH, .8)])
    knocks *= curve([(0, .1), (float(seconds(14)), 1), (LENGTH, 1)])
    knocks = near * knocks + (1 - near) * 1.1 * lowpass(knocks, 260)
    train, brakes = rumble()
    held = pad()
    return {
        "piano": .36 * (piano + .16 * room(piano, 1.8, 2800, seed=2)),
        "lead": .23 * (lead + .30 * echo(lead) + .17 * room(lead, 2.4, 3200, seed=3)),
        "bass": .25 * round_bass(),
        "glass": .07 * (bells + .5 * echo(bells) + .6 * room(bells, 3.0, 4500, seed=5)),
        "chime": .065 * (.55 * bell + tiles(bell)),
        "pad": .016 * (held + .5 * room(held, 2.5, 2000, seed=6)),
        "wheels": .47 * (knocks + .22 * room(knocks, 1.6, 2200, seed=7)),
        "ticks": .56 * ticks(),
        "rumble": .30 * train + .5 * (brakes + .8 * tiles(brakes)),
        "air": .03 * still_room(),
    }


def print_notes():
    """Every bar with its chords, and every rub of a semitone (or an octave more) between lead, glass, bass and chord."""
    names = "C Db D Eb E F Gb G Ab A Bb B".split()
    name = lambda note: names[note % 12] + str(note // 12 - 1)
    glass_line = [(4 * bar + beat, 1, midi(note), bar) for bar, beat, note in GLASS]
    for bar, (section, start) in enumerate(BARS):
        show = lambda voice: " ".join(f"{name(n)}@{b - start:g}" for b, _, n, at in voice if at == bar)
        print(f"{bar:2} {float(seconds(start)):6.1f}s {section:8} {' '.join(c[2] for c in CHORD_LINE if c[4] == bar):13} "
              f"bass {show(BASS):26} lead {show(LEAD):44} {show(glass_line)}")
        for begin, beats, chord, _, at in CHORD_LINE:
            if at != bar:
                continue
            under = [midi(x) for x in CHORDS[chord].split()]
            for label, voice in (("lead", LEAD), ("glass", glass_line), ("bass", BASS)):
                for b, long, note, _ in voice:
                    shared = min(b + long, begin + beats) - max(b, begin)
                    if shared > 0:
                        for other in under:
                            if abs(note - other) % 12 == 1 and note > other or other - note in (1, 13):
                                print(f"       ~ {label} {name(note)} over {name(other)} in {chord}, {shared:g} beats")


if __name__ == "__main__":
    if sys.argv[1:] == ["notes"]:
        print_notes()
    else:
        mix = sum(voices().values())
        studio.finish("terminus", fade(mix, .5, 5))
