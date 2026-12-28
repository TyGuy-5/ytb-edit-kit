#!/usr/bin/env python3
"""Generate clean, subtle, 100% original royalty-free starter SFX (48kHz stereo WAV)
for ytb-edit-kit/sfx/ matching the names expected by tools/edit_kit/build.py."""
import math
import os
import random
import struct
import wave

SR = 48000
OUT_DIR = "/Users/tylercelotta/Desktop/AI_Project_Directory/ytb-edit-kit/sfx"
os.makedirs(OUT_DIR, exist_ok=True)


def write_wav(name, samples_l, samples_r=None):
    if samples_r is None:
        samples_r = samples_l
    path = os.path.join(OUT_DIR, f"{name}.wav")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for l, r in zip(samples_l, samples_r):
            cl = max(-1.0, min(1.0, l))
            cr = max(-1.0, min(1.0, r))
            frames += struct.pack("<hh", int(cl * 32767), int(cr * 32767))
        wf.writeframes(bytes(frames))
    print(f"Wrote {path} ({len(samples_l)/SR:.3f}s)")


def biquad_lp(data, cutoff_hz):
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    a = dt / (rc + dt)
    out = []
    y = 0.0
    for x in data:
        y = y + a * (x - y)
        out.append(y)
    return out


def biquad_hp(data, cutoff_hz):
    lp = biquad_lp(data, cutoff_hz)
    return [x - y for x, y in zip(data, lp)]


def make_whoosh():
    # Soft cinematic air whoosh (stereo panned swept bandpass noise)
    rng = random.Random(42)
    dur = 0.42
    n = int(SR * dur)
    raw = [rng.uniform(-1, 1) for _ in range(n)]
    out_l, out_r = [], []
    lp_l = lp_r = 0.0
    hp_l = hp_r = 0.0
    for i in range(n):
        t = i / n
        env = math.sin(math.pi * t) ** 1.8
        fc = 180.0 + 1800.0 * (math.sin(math.pi * t) ** 1.4)
        a_lp = min(0.95, 2.0 * math.pi * fc / SR)
        a_hp = min(0.95, 2.0 * math.pi * (fc * 0.25) / SR)
        x = raw[i]
        lp_l += a_lp * (x - lp_l)
        hp_l += a_hp * (lp_l - hp_l)
        bp = lp_l - hp_l
        pan = 0.25 + 0.5 * t
        s = bp * env * 1.4
        out_l.append(s * (1.0 - pan * 0.4))
        out_r.append(s * (0.6 + pan * 0.4))
    write_wav("whoosh", out_l, out_r)


def make_pop():
    # Warm tactile UI pop (short pitch drop sine + soft transient)
    dur = 0.14
    n = int(SR * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 210.0 + 360.0 * math.exp(-t * 36.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.sin(min(1.0, t / 0.004) * math.pi / 2) * math.exp(-t * 28.0)
        out.append(math.sin(phase) * env * 0.65)
    write_wav("pop", out)


def make_click():
    # Crisp subtle mechanical click
    rng = random.Random(7)
    dur = 0.07
    n = int(SR * dur)
    noise = biquad_hp([rng.uniform(-1, 1) for _ in range(n)], 1800.0)
    out = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 140.0)
        tone = math.sin(2.0 * math.pi * 1450.0 * t) * math.exp(-t * 110.0)
        out.append((noise[i] * 0.35 + tone * 0.55) * env * 0.85)
    write_wav("click", out)


def make_ding():
    # Soft clean bell chime (fundamental + gentle harmonics)
    dur = 0.65
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        atk = min(1.0, t / 0.006)
        s = (
            math.sin(2 * math.pi * 880 * t) * math.exp(-t * 5.2) * 0.5
            + math.sin(2 * math.pi * 1760 * t) * math.exp(-t * 8.5) * 0.25
            + math.sin(2 * math.pi * 2637 * t) * math.exp(-t * 12.0) * 0.12
        )
        out.append(s * atk * 0.55)
    write_wav("ding", out)


def make_typing():
    # Series of subtle soft key taps
    rng = random.Random(19)
    dur = 0.55
    n = int(SR * dur)
    out = [0.0] * n
    offsets = [0.02, 0.10, 0.17, 0.26, 0.34, 0.41, 0.48]
    for off in offsets:
        base = int(off * SR)
        f = rng.uniform(900, 1600)
        for j in range(int(0.035 * SR)):
            idx = base + j
            if idx >= n:
                break
            t = j / SR
            env = math.exp(-t * 180.0)
            out[idx] += (rng.uniform(-1, 1) * 0.25 + math.sin(2 * math.pi * f * t) * 0.35) * env * 0.55
    write_wav("typing", out)


def make_hit():
    # Tight subtle punch/thud for emphasis cuts
    rng = random.Random(11)
    dur = 0.28
    n = int(SR * dur)
    noise = biquad_lp([rng.uniform(-1, 1) for _ in range(n)], 500.0)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 55.0 + 130.0 * math.exp(-t * 26.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.exp(-t * 14.0)
        out.append((math.sin(phase) * 0.7 + noise[i] * 0.4) * env * 0.75)
    write_wav("hit", out)


def make_boom():
    # Subtle cinematic low-end boom (fits Style B transitions!)
    dur = 1.1
    n = int(SR * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 42.0 + 68.0 * math.exp(-t * 8.0)
        phase += 2.0 * math.pi * freq / SR
        atk = min(1.0, t / 0.015)
        env = atk * math.exp(-t * 2.8)
        out.append((math.sin(phase) * 0.78 + math.sin(phase * 2) * 0.12) * env * 0.8)
    write_wav("boom", out)


def make_error():
    # Gentle low double-tone buzz/alert
    dur = 0.32
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        freq = 240.0 if t < 0.15 else 190.0
        local_t = t if t < 0.15 else t - 0.15
        env = math.sin(min(1.0, local_t / 0.01) * math.pi / 2) * math.exp(-local_t * 10.0)
        s = math.sin(2 * math.pi * freq * t) * 0.45 + math.sin(2 * math.pi * freq * 1.5 * t) * 0.15
        out.append(s * env * 0.55)
    write_wav("error", out)


def make_scratch():
    # Short filtered downward chirp/sweep
    rng = random.Random(31)
    dur = 0.30
    n = int(SR * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / n
        freq = 1200.0 * (0.25 ** t) + 120.0 * math.sin(t * 28.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.sin(math.pi * t) ** 0.7
        out.append((math.sin(phase) * 0.35 + rng.uniform(-1, 1) * 0.18) * env * 0.5)
    write_wav("scratch", out)


if __name__ == "__main__":
    make_whoosh()
    make_pop()
    make_click()
    make_ding()
    make_typing()
    make_hit()
    make_boom()
    make_error()
    make_scratch()
