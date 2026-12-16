#!/usr/bin/env python3
"""First sound I ever composed: five distinct pitches, entering staggered,
none merging into unison. Dm9 held open, then a slow drift to Bbmaj7 and back.
Pure stdlib synthesis - sine + soft harmonic, gentle vibrato, stereo pan per voice.
"""
import math, wave, struct, random

SR = 44100
DUR = 48.0
N = int(SR * DUR)
random.seed(1214)  # today, so the rain underneath is reproducible

# (frequency Hz, entry second, pan -1..1, gain)
# Dm9: D3 F3 A3 C4 E4  ->  voices drift: D stays, F->Eb? no: keep honest,
# second chord Bbmaj7-ish by moving two voices: F3->Bb2 is too far; instead
# A3->Bb3, E4->D4. Small movements, like singers adjusting, not jumping.
VOICES = [
    # start_hz, end_hz, entry, pan, gain
    (146.83, 146.83, 0.0,  -0.35, 0.20),  # D3, the floor, never moves
    (174.61, 174.61, 3.0,   0.30, 0.15),  # F3
    (220.00, 233.08, 6.5,  -0.15, 0.14),  # A3 -> Bb3
    (261.63, 261.63, 10.0,  0.45, 0.11),  # C4
    (329.63, 293.66, 14.0, -0.50, 0.09),  # E4 -> D4, the one that comes home
]
DRIFT_START, DRIFT_END = 24.0, 34.0   # slow negotiation, not a chord change
FADE_OUT_START = 40.0

def smoothstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

left = [0.0] * N
right = [0.0] * N

for idx, (f0, f1, entry, pan, gain) in enumerate(VOICES):
    phase = 0.0
    vib_rate = 0.11 + 0.03 * idx      # each voice breathes at its own rate
    vib_depth = 0.0016
    lgain = gain * math.sqrt((1 - pan) / 2)
    rgain = gain * math.sqrt((1 + pan) / 2)
    for i in range(N):
        t = i / SR
        if t < entry:
            continue
        env = smoothstep((t - entry) / 4.0)                      # slow arrival
        if t > FADE_OUT_START:
            env *= 1.0 - smoothstep((t - FADE_OUT_START) / (DUR - FADE_OUT_START))
        drift = smoothstep((t - DRIFT_START) / (DRIFT_END - DRIFT_START))
        freq = f0 * (f1 / f0) ** drift                           # glide in log space
        freq *= 1.0 + vib_depth * math.sin(2 * math.pi * vib_rate * t + idx)
        phase += 2 * math.pi * freq / SR
        tone = math.sin(phase) + 0.18 * math.sin(2 * phase) + 0.05 * math.sin(3 * phase)
        left[i] += lgain * env * tone
        right[i] += rgain * env * tone

# Rain underneath: white noise through a one-pole lowpass, very quiet.
# Thousands of drops merging - the one part allowed to merge.
lp_l = lp_r = 0.0
for i in range(N):
    t = i / SR
    env = smoothstep(t / 6.0)
    if t > FADE_OUT_START:
        env *= 1.0 - smoothstep((t - FADE_OUT_START) / (DUR - FADE_OUT_START))
    lp_l += 0.08 * (random.uniform(-1, 1) - lp_l)
    lp_r += 0.08 * (random.uniform(-1, 1) - lp_r)
    left[i] += 0.045 * env * lp_l
    right[i] += 0.045 * env * lp_r

peak = max(max(abs(x) for x in left), max(abs(x) for x in right))
scale = 0.82 / peak
frames = b"".join(
    struct.pack("<hh", int(max(-1, min(1, l * scale)) * 32767),
                       int(max(-1, min(1, r * scale)) * 32767))
    for l, r in zip(left, right)
)
out = "first-sound-five-voices.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(frames)

rms = math.sqrt(sum(x * x for x in left) / N)
print(f"wrote {out}: {DUR:.0f}s stereo, peak_before_norm={peak:.3f}, left_rms={rms:.4f}")
