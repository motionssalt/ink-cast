#!/usr/bin/env python3
"""Our own synthesised sound effects, deterministic. Usage: sfx.py OUT_DIR"""
import os, sys, wave, zlib
import numpy as np

SR = 48000


def t(d):
    return np.arange(int(d * SR)) / SR


def noise(name, d, smooth=1):
    x = np.random.default_rng(zlib.crc32(name.encode())).uniform(-1, 1, int(d * SR))
    return np.convolve(x, np.ones(smooth) / smooth, mode="same")


def tone(f, d, decay):
    return np.sin(2 * np.pi * f * t(d)) * np.exp(-t(d) * decay)


def burst(name, d, smooth, decay):
    return noise(name, d, smooth) * np.exp(-t(d) * decay)


def bursts(name, times, d, smooth, decay, total):
    out = np.zeros(int(total * SR))
    for i, at in enumerate(times):
        b = burst(f"{name}{i}", d, smooth, decay)
        a = int(at * SR)
        out[a:a + len(b)] += b[:len(out) - a]
    return out


def engine():
    x = t(1.6)
    return (np.sign(np.sin(2 * np.pi * 46 * x)) * .4 + noise("engine", 1.6, 40) * 2) * (.6 + .4 * np.sin(2 * np.pi * 11 * x))


SOUNDS = {
    "sfx_cloth": lambda: burst("cloth", .35, 6, 9) * np.sin(np.pi * t(.35) / .35),
    "sfx_thump": lambda: tone(72, .3, 16) + burst("thump", .3, 60, 30),
    "sfx_step": lambda: bursts("step", [0, .28], .09, 25, 45, .5),
    "sfx_sting": lambda: (tone(220, 1.2, 3) + tone(233, 1.2, 3) + tone(440, 1.2, 4) * .5),
    "sfx_market": lambda: noise("market", 2.0, 18) * (.6 + .4 * np.sin(2 * np.pi * 2.3 * t(2.0))),
    "sfx_coin": lambda: tone(3150, .5, 12) + tone(4720, .5, 16) * .6,
    "sfx_paper": lambda: bursts("paper", [0, .07, .13, .22], .08, 2, 40, .4),
    "sfx_tap": lambda: tone(900, .08, 60) + burst("tap", .08, 4, 80),
    "sfx_whoosh": lambda: noise("whoosh", .45, 30) * np.sin(np.pi * t(.45) / .45) ** 2,
    "sfx_street": lambda: noise("street", 2.0, 120) + tone(96, 2.0, 0) * .03,
    "sfx_horn": lambda: (tone(410, .45, 0) + tone(515, .45, 0)) * np.minimum(1, (.45 - t(.45)) * 30),
    "sfx_engine": engine,
    "sfx_metal": lambda: tone(520, .7, 8) + tone(1370, .7, 10) * .6 + burst("metal", .7, 3, 45),
    "sfx_crickets": lambda: tone(4300, 2.0, 0) * (np.sin(2 * np.pi * 14 * t(2.0)) > .3) * (np.sin(2 * np.pi * 1.6 * t(2.0)) > 0),
}


def make(name):
    """Peak -6 dBFS with 5 ms fades."""
    x = SOUNDS[name]().astype(np.float64)
    n = int(.005 * SR)
    ramp = np.linspace(0, 1, n)
    x[:n] *= ramp
    x[-n:] *= ramp[::-1]
    return (x / np.abs(x).max() * .5 * 32767).astype("<i2")


def render(out):
    os.makedirs(out, exist_ok=True)
    for name in SOUNDS:
        with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(make(name).tobytes())


if __name__ == "__main__":
    render(sys.argv[1])
