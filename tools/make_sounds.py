#!/usr/bin/env python3
"""Synthesizes the charged attack's two sounds into audio/sfx (needs numpy and ffmpeg).

    python tools/make_sounds.py
"""
import subprocess, tempfile, wave
from pathlib import Path
import numpy as np

SFX = Path(__file__).resolve().parent.parent / "audio" / "sfx"
RATE = 44100


def save(name: str, sound: np.ndarray) -> None:
    sound = sound / np.abs(sound).max() * 0.85
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "x.wav"
        with wave.open(str(wav), "wb") as out:
            out.setnchannels(1); out.setsampwidth(2); out.setframerate(RATE)
            out.writeframes((sound * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-q:a", "4", str(SFX / f"{name}.ogg")], check=True)


def charged() -> np.ndarray:
    """A blade ringing: a quick rising scrape into inharmonic bell tones."""
    t = np.arange(int(RATE * 0.8)) / RATE
    ring = sum(a * np.sin(2 * np.pi * 1180 * k * t) * np.exp(-t * d)
               for k, a, d in ((1, 1.0, 6), (1.004, .6, 6), (2.76, .5, 9), (5.4, .25, 14)))
    ring *= np.clip(t / 0.06, 0, 1)
    sweep = np.sin(2 * np.pi * np.cumsum(500 + 5000 * np.clip(t / 0.12, 0, 1)) / RATE) * np.exp(-((t - 0.07) / 0.035) ** 2)
    return ring + 0.35 * sweep


def heavy_hit() -> np.ndarray:
    """A low thud with a crunch of noise and a short metal ring on top."""
    t = np.arange(int(RATE * 0.55)) / RATE
    thud = np.sin(2 * np.pi * np.cumsum(45 + 130 * np.exp(-t * 22)) / RATE) * np.exp(-t * 9)
    noise = np.convolve(np.random.default_rng(4).normal(size=t.size), np.ones(9) / 9, "same") * np.exp(-t * 26)
    ring = np.sin(2 * np.pi * 1730 * t) * np.exp(-t * 18) + np.sin(2 * np.pi * 2590 * t) * np.exp(-t * 24)
    return thud + 1.3 * noise + 0.14 * ring


save("charged", charged())
save("heavy_hit", heavy_hit())
