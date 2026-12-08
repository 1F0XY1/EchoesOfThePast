"""Make the T30 placeholder sounds (horn call, drum roll, non-verbal shout).

The sounds are synthesised here from sine waves, noise and simple filters, so
they are original work of this project and use no third-party recording.
They are generic stand-ins [F] for the alarm and shout cues, to be replaced in
the audio pass (T88). Nothing about them is a historical claim.

Usage (from the repo root):  python tools/audio/make_placeholder_sounds.py
Writes 16-bit mono 44.1 kHz WAV files to SourceAudio/Placeholder/ (LFS).
The output is the same on every run (fixed random seed).
"""
import math
import os
import random
import struct
import wave

RATE = 44100
OUT_DIR = os.path.join("SourceAudio", "Placeholder")


def write_wav(name, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    scale = 0.89 / peak  # about -1 dBFS
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * scale)) * 32767)) for s in samples))
    print(f"wrote {path} ({len(samples) / RATE:.2f} s)")


def envelope(t, length, attack, release):
    if t < attack:
        return t / attack
    if t > length - release:
        return max(0.0, (length - t) / release)
    return 1.0


def lowpass(samples, cutoff):
    a = 1.0 - math.exp(-2.0 * math.pi * cutoff / RATE)
    y, out = 0.0, []
    for s in samples:
        y += a * (s - y)
        out.append(y)
    return out


def horn(length=1.8, f0=196.0):
    """Brass-like call: harmonics 1..8 with falling weights, slow vibrato, small pitch rise at the start."""
    out, phase = [], 0.0
    for n in range(int(length * RATE)):
        t = n / RATE
        rise = 1.0 - 0.06 * math.exp(-t / 0.08)
        vib = 1.0 + 0.006 * math.sin(2 * math.pi * 5.2 * t) * min(1.0, t / 0.4)
        phase += 2 * math.pi * f0 * rise * vib / RATE
        bright = 0.55 + 0.45 * min(1.0, t / 0.15)
        s = sum((bright ** (k - 1)) / k * math.sin(k * phase) for k in range(1, 9))
        out.append(s * envelope(t, length, 0.07, 0.35))
    return lowpass(out, 2600.0)


def drum_roll(length=1.8, seed=30):
    """Low drum roll: hits that speed up, each a falling-pitch sine plus a short noise burst."""
    rng = random.Random(seed)
    out = [0.0] * int(length * RATE)
    t, gap = 0.0, 0.16
    while t < length - 0.25:
        amp = 0.6 + 0.4 * (t / length) + rng.uniform(-0.08, 0.08)
        start = int(t * RATE)
        phase = 0.0
        for n in range(int(0.35 * RATE)):
            i = start + n
            if i >= len(out):
                break
            u = n / RATE
            f = 70.0 + 60.0 * math.exp(-u / 0.03)
            phase += 2 * math.pi * f / RATE
            body = math.sin(phase) * math.exp(-u / 0.12)
            skin = rng.uniform(-1, 1) * math.exp(-u / 0.015) * 0.35
            out[i] += amp * (body + skin)
        t += gap + rng.uniform(-0.01, 0.01)
        gap = max(0.07, gap * 0.92)
    fade = int(0.05 * RATE)
    for n in range(fade):
        out[-1 - n] *= n / fade
    return lowpass(out, 3000.0)


def resonator(samples, freq, bw):
    """Two-pole band-pass (formant)."""
    r = math.exp(-math.pi * bw / RATE)
    c1, c2 = 2 * r * math.cos(2 * math.pi * freq / RATE), -r * r
    gain = 1 - r
    y1 = y2 = 0.0
    out = []
    for s in samples:
        y = gain * s + c1 * y1 + c2 * y2
        y2, y1 = y1, y
        out.append(y)
    return out


def shout(length=0.5, seed=31):
    """Short wordless "hah" call: falling-pitch pulse train through three open-vowel formants, a little breath noise."""
    rng = random.Random(seed)
    src, phase = [], 0.0
    for n in range(int(length * RATE)):
        t = n / RATE
        f = 240.0 - 70.0 * (t / length) + 8.0 * math.sin(2 * math.pi * 6 * t)
        phase += f / RATE
        pulse = (phase % 1.0) * 2.0 - 1.0  # sawtooth stands in for the glottal source
        breath = rng.uniform(-1, 1) * 0.15
        src.append((pulse + breath) * envelope(t, length, 0.03, 0.18))
    out = [0.0] * len(src)
    for freq, bw, g in ((800, 90, 1.0), (1250, 110, 0.6), (2600, 160, 0.25)):
        for i, v in enumerate(resonator(src, freq, bw)):
            out[i] += g * v
    return out


if __name__ == "__main__":
    write_wav("SW_Horn_Placeholder.wav", horn())
    write_wav("SW_Drum_Placeholder.wav", drum_roll())
    write_wav("SW_Shout_Placeholder.wav", shout())
