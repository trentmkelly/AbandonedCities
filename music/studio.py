"""What all tracks share: a room, a few filters, the mastering, and a way to look at the result.

Everything is mono at 44.1 kHz, like the discs of the game: only mono sounds get quieter with distance. A track is a script that
adds up sounds in one long array and hands it to finish(). How the sounds themselves are made is up to each track.
"""
import os
import re
import subprocess
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE = 44100
LOUDNESS = -16.0  # LUFS. The discs of the game are between -22 and -13
PEAK = 10 ** (-1.5 / 20)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RECORDS = os.path.join(ROOT, "common/src/main/resources/assets/abandonedcities/sounds/records")
DRAFTS = os.path.join(ROOT, "maps/music")  # not in git


def hz(note):
    """Frequency of a MIDI note; 69 is the A at 440 Hz. Fractions are fine."""
    return 440.0 * 2 ** ((np.asarray(note, dtype=float) - 69) / 12)


def silence(seconds):
    return np.zeros(int(round(seconds * RATE)))


def place(track, sound, seconds, gain=1.0):
    """Adds a sound to a track in place. What does not fit at the end is cut off."""
    start = int(round(seconds * RATE))
    if start < 0:
        sound, start = sound[-start:], 0
    end = min(len(track), start + len(sound))
    if end > start:
        track[start:end] += gain * sound[:end - start]


def lowpass(x, cutoff, order=2):
    return signal.sosfilt(signal.butter(order, cutoff, "lowpass", fs=RATE, output="sos"), x)


def highpass(x, cutoff, order=2):
    return signal.sosfilt(signal.butter(order, cutoff, "highpass", fs=RATE, output="sos"), x)


def bandpass(x, low, high, order=2):
    return signal.sosfilt(signal.butter(order, [low, high], "bandpass", fs=RATE, output="sos"), x)


def room(x, seconds=2.5, dark=4000.0, early=0.02, seed=1):
    """Only the echo of a room, as long as x. 'seconds' is how long it takes to fade by 60 dB, 'dark' how high it still sounds at first."""
    random = np.random.default_rng(seed)
    length = int(seconds * 1.2 * RATE)
    t = np.arange(length) / RATE
    noise = random.standard_normal(length)
    # High notes die away sooner, as they do in real rooms
    answer = np.zeros(length)
    for low, high, life in ((80, 500, 1.0), (500, 2000, 0.8), (2000, max(2100.0, dark), 0.5)):
        answer += bandpass(noise, low, high) * 10 ** (-3 * t / (seconds * life))
    answer *= np.minimum(1, t / 0.008)
    answer = np.concatenate([np.zeros(int(early * RATE)), answer])
    answer /= np.sqrt(np.sum(answer ** 2))
    return signal.fftconvolve(x, answer)[:len(x)]


def fade(x, rise=0.0, fall=0.0):
    """Softens both ends, in seconds."""
    x = x.copy()
    a, b = int(rise * RATE), int(fall * RATE)
    if a:
        x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b:
        x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def _loudness(path):
    log = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    read = lambda pattern: float(re.findall(pattern, log)[-1])
    return read(r"I:\s+(-?[\d.]+) LUFS"), read(r"LRA:\s+([\d.]+) LU"), read(r"Peak:\s+(-?[\d.]+) dBFS")


def _limit(x):
    """Turns down the few moments that are too loud, smoothly and in advance."""
    window = int(0.008 * RATE) | 1
    need = np.minimum(1, PEAK / np.maximum(np.abs(x), 1e-9))
    from scipy.ndimage import minimum_filter1d
    held = minimum_filter1d(need, 2 * window + 1)
    smooth = signal.fftconvolve(held, np.hanning(window) / np.hanning(window).sum(), mode="same")
    return np.clip(x * np.minimum(smooth, 1), -PEAK, PEAK)


def _write(path, x):
    wavfile.write(path, RATE, (np.clip(x, -1, 1) * 32767).astype(np.int16))


def finish(name, mix):
    """Masters a track, writes it as WAV (to listen to) and OGG (for the mod), and draws it. Returns the path of the picture."""
    if not np.all(np.isfinite(mix)):
        raise ValueError("The mix has numbers in it that are none")
    os.makedirs(RECORDS, exist_ok=True)
    os.makedirs(DRAFTS, exist_ok=True)
    wav, ogg = os.path.join(DRAFTS, name + ".wav"), os.path.join(RECORDS, name + ".ogg")
    mix = highpass(mix - np.mean(mix), 28)
    mix = fade(mix / np.max(np.abs(mix)), 0.005, 0.05)
    gain = 0.5
    for _ in range(5):
        _write(wav, _limit(mix * gain))
        gain *= 10 ** ((LOUDNESS - _loudness(wav)[0]) / 20)
    done = _limit(mix * gain)
    _write(wav, done)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libvorbis", "-q:a", "3", "-ac", "1", "-map_metadata", "-1",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", ogg], check=True)
    loud, spread, peak = _loudness(ogg)
    limited = np.mean(np.abs(mix * gain) > PEAK)
    print(f"{name}: {len(done) / RATE:.1f} s, {os.path.getsize(ogg) // 1024} KB, {loud} LUFS, range {spread} LU, peak {peak} dB, "
          f"{limited:.3%} of it had to be limited")
    _warn(done, limited)
    return look(name, done)


def _warn(x, limited):
    if limited > 0.002:
        print("  ! The limiter works hard, so single sounds are far louder than the rest. Turn those down instead")
    jumps = np.abs(np.diff(x, 2))
    near = np.sqrt(signal.fftconvolve(jumps ** 2, np.ones(2001) / 2001, mode="same").clip(1e-12))
    clicks = np.flatnonzero((jumps > 25 * near) & (jumps > 0.05))
    if len(clicks):
        seconds = sorted({round(c / RATE, 1) for c in clicks})
        print(f"  ! Clicks at {seconds[:12]} s. Does every sound start and end at zero?")
    blocks = x[:len(x) // RATE * RATE].reshape(-1, RATE)
    quiet = np.sqrt(np.mean(blocks ** 2, axis=1)) < 0.003
    if quiet[3:-3].any():
        print(f"  ! Nearly silent in the middle, at {np.flatnonzero(quiet[3:-3])[:10] + 3} s")
    f, p = signal.welch(x, RATE, nperseg=8192)
    share = lambda low, high: p[(f >= low) & (f < high)].sum() / p.sum()
    print("  where the energy is: " + ", ".join(f"{low}-{high} Hz {share(low, high):.0%}" for low, high in
                                                  ((28, 120), (120, 400), (400, 1200), (1200, 4000), (4000, 16000))))


def look(name, x=None, start=0.0, end=None):
    """Draws loudness, spectrum and which of the twelve notes sound. Give start and end in seconds to look closer."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    if x is None:
        x = wavfile.read(os.path.join(DRAFTS, name + ".wav"))[1] / 32768
    end = min(end or len(x) / RATE, len(x) / RATE)
    part = f"-{start:.0f}-{end:.0f}" if start or end < len(x) / RATE else ""
    x = x[int(start * RATE):int(end * RATE)]
    size = 8192
    f, t, s = signal.stft(x, RATE, nperseg=size, noverlap=size - max(256, len(x) // 1800))
    t = t + start
    power = np.abs(s) ** 2
    figure, (a, b, c) = plt.subplots(3, 1, figsize=(18, 12), sharex=True, height_ratios=[1, 3, 1.5], constrained_layout=True)
    level = np.sqrt(signal.fftconvolve(x ** 2, np.ones(RATE // 10) / (RATE // 10), mode="same").clip(1e-10))
    step = max(1, len(x) // 4000)
    a.plot(np.arange(0, len(x), step) / RATE + start, 20 * np.log10(level[::step]), lw=0.8)
    a.set(ylabel="loudness, dB", ylim=(-60, 0), title=f"{name}, {start:.0f} to {end:.0f} s")
    a.grid(alpha=0.3)
    keep = (f > 27) & (f < 16000)
    b.pcolormesh(t, f[keep], 10 * np.log10(power[keep] + 1e-12), vmin=-100, vmax=-25, cmap="magma", shading="nearest", rasterized=True)
    b.set(yscale="log", ylabel="Hz")
    notes = np.round(12 * np.log2(np.maximum(f, 1) / 440) + 69).astype(int)
    chroma = np.array([power[(notes % 12 == n) & (f > 60) & (f < 2500)].sum(axis=0) for n in range(12)])
    c.pcolormesh(t, np.arange(12), chroma / (chroma.max(axis=0) + 1e-12), cmap="viridis", shading="nearest")
    c.set_yticks(range(12), "C C# D D# E F F# G G# A A# B".split())
    c.set(xlabel="seconds", ylabel="notes")
    path = os.path.join(DRAFTS, name + part + ".png")
    figure.savefig(path, dpi=75)
    plt.close(figure)
    print("  picture: " + os.path.abspath(path))
    return path


if __name__ == "__main__":
    # python3 music/studio.py terminus 40 55
    look(sys.argv[1], start=float(sys.argv[2]) if len(sys.argv) > 2 else 0.0, end=float(sys.argv[3]) if len(sys.argv) > 3 else None)
