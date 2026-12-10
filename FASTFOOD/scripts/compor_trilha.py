"""Trilha original do trailer (feita aqui, por código: sem direitos de terceiros).

120 BPM, 24 compassos de 2 s = 48 s, em Dó maior (C - G - Am - F):
  compassos 0-1   intro: acordes suaves e chimbal
  compassos 2-8   verso: bumbo, chimbal, baixo, arpejo
  compasso 9      subida: caixa acelerando e ruído subindo (o drop vem em 20 s)
  compassos 10-19 drop: bumbo em todo tempo, caixa no 2 e 4, baixo pulsando, melodia
  compassos 20-23 final: acordes, última frase e um acorde final que se apaga
Uso:  python compor_trilha.py [saida.wav]
"""
import array
import math
import os
import random
import struct
import sys
import wave

SR = 44100
BPM = 120
BEAT = 60 / BPM
BAR = 4 * BEAT
BARS = 24
N = int(SR * BAR * BARS) + SR // 2

L = array.array("f", bytes(4 * N))
R = array.array("f", bytes(4 * N))
rnd = random.Random(7)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(t0, samples, gain=1.0, pan=0.0):
    i0 = int(t0 * SR)
    gl, gr = gain * (1 - max(pan, 0)), gain * (1 + min(pan, 0))
    for k, s in enumerate(samples):
        i = i0 + k
        if i >= N:
            break
        L[i] += s * gl
        R[i] += s * gr


def kick():
    out, ph = [], 0.0
    for k in range(int(0.35 * SR)):
        t = k / SR
        f = 45 + 110 * math.exp(-t * 28)
        ph += 2 * math.pi * f / SR
        out.append(math.sin(ph) * math.exp(-t * 9) + (0.3 * math.exp(-t * 300) if t < 0.01 else 0))
    return out


def snare():
    out, prev = [], 0.0
    for k in range(int(0.22 * SR)):
        t = k / SR
        n = rnd.uniform(-1, 1)
        hp = n - prev
        prev = n
        out.append(0.55 * hp * math.exp(-t * 18) + 0.35 * math.sin(2 * math.pi * 185 * t) * math.exp(-t * 30))
    return out


def hat(open_=False):
    out, prev = [], 0.0
    dec = 12 if open_ else 55
    for k in range(int((0.25 if open_ else 0.06) * SR)):
        t = k / SR
        n = rnd.uniform(-1, 1)
        out.append((n - prev) * math.exp(-t * dec) * 0.5)
        prev = n
    return out


def tone(freq, dur, harm, attack=0.005, decay=3.0, sustain=0.0, vib=0.0):
    """Soma de harmônicos (harm: lista de amplitudes), envelope ataque + queda exponencial."""
    out = []
    n = int(dur * SR)
    for k in range(n):
        t = k / SR
        env = min(t / attack, 1.0) * (sustain + (1 - sustain) * math.exp(-t * decay))
        rel = min(1.0, (n - k) / (0.02 * SR))
        f = freq * (1 + vib * math.sin(2 * math.pi * 5.5 * t))
        s = 0.0
        for h, a in enumerate(harm, 1):
            s += a * math.sin(2 * math.pi * f * h * t)
        out.append(s * env * rel)
    return out


SAW = [1, 0.5, 0.33, 0.25, 0.2]
SQUARE = [1, 0, 0.33, 0, 0.2, 0, 0.14]
SOFT = [1, 0.3, 0.1]

CHORDS = [[60, 64, 67], [59, 62, 67], [57, 60, 64], [57, 60, 65]]   # C, G/B, Am, F/A
ROOTS = [36, 43, 45, 41]
MELODY = [
    [72, None, 74, 76, None, 79, 76, 74],
    [74, None, 71, 74, None, 79, 74, 71],
    [72, None, 76, 79, None, 81, 79, 76],
    [77, None, 76, 74, 72, None, 69, 72],
]
MELODY_END = [77, 76, 74, 72, 74, 76, 79, None]


def chord_at(bar):
    return bar % 4


for bar in range(BARS):
    t = bar * BAR
    c = chord_at(bar)
    intro, verse, build, drop, outro = bar < 2, 2 <= bar <= 8, bar == 9, 10 <= bar <= 19, bar >= 20

    # acordes (pad): sempre, mais baixos no drop
    if not build:
        for m in CHORDS[c]:
            g = 0.10 if drop else 0.14
            add(t, tone(midi(m), BAR if bar < BARS - 1 else BAR * 1.2, SOFT, attack=0.25, decay=0.6, sustain=0.5), g, pan=-0.3)
            add(t + 0.012, tone(midi(m) * 1.004, BAR, SOFT, attack=0.25, decay=0.6, sustain=0.5), g * 0.7, pan=0.3)

    # bateria
    for b in range(4):
        tb = t + b * BEAT
        if verse and b in (0, 2):
            add(tb, kick(), 0.9)
        if drop:
            add(tb, kick(), 1.0)
            if b in (1, 3):
                add(tb, snare(), 0.8)
        for e in range(2):
            if (verse or drop) or (intro and e == 1):
                add(tb + e * BEAT / 2, hat(open_=drop and e == 1), 0.35 if drop else 0.25, pan=0.25)
    if build:
        # caixa acelerando: semínimas, colcheias, semicolcheias, fusas
        steps = [BEAT] * 1 + [BEAT / 2] * 2 + [BEAT / 4] * 4 + [BEAT / 8] * 8
        tb = t
        for k, st in enumerate(steps):
            add(tb, snare(), 0.35 + 0.5 * k / len(steps))
            tb += st
        # ruído subindo
        out, prev = [], 0.0
        for k in range(int(BAR * SR)):
            x = k / (BAR * SR)
            n = rnd.uniform(-1, 1)
            out.append((n - prev * (1 - x)) * 0.25 * x * x)
            prev = n
        add(t, out, 0.8)
        add(t, tone(midi(ROOTS[c] + 12), BAR, SAW, attack=1.5, decay=0.0, sustain=1.0), 0.15)

    # baixo: colcheias (verso) ou oitavas pulsando (drop)
    if verse or drop:
        for e in range(8):
            m = ROOTS[c] + (12 if drop and e % 2 else 0)
            add(t + e * BEAT / 2, tone(midi(m), BEAT / 2 * 0.9, SAW, attack=0.004, decay=7), 0.32)
    if outro and bar < BARS - 1:
        add(t, tone(midi(ROOTS[c]), BAR, SAW, attack=0.01, decay=1.5), 0.3)

    # arpejo (verso) e melodia (drop e final)
    if verse:
        notes = CHORDS[c] + [CHORDS[c][0] + 12]
        seq = [notes[0], notes[1], notes[2], notes[3], notes[2], notes[1], notes[0], notes[1]]
        for e, m in enumerate(seq):
            add(t + e * BEAT / 2, tone(midi(m + 12), BEAT / 2, SQUARE, attack=0.003, decay=10), 0.10, pan=0.4)
    if drop or (outro and bar < BARS - 1):
        line = MELODY_END if bar in (19, BARS - 2) else MELODY[c]
        for e, m in enumerate(line):
            if m is not None:
                add(t + e * BEAT / 2, tone(midi(m), BEAT / 2 * 0.95, SQUARE, attack=0.004, decay=4, sustain=0.3, vib=0.004), 0.16)
                add(t + e * BEAT / 2 + 0.18, tone(midi(m), BEAT / 2 * 0.9, SQUARE, attack=0.004, decay=6), 0.05, pan=0.6)

# batida de impacto no drop e acorde final
add(10 * BAR, kick(), 0.6)
crash, prev = [], 0.0
for k in range(int(1.5 * SR)):
    n = rnd.uniform(-1, 1)
    crash.append((n - prev) * 0.4 * math.exp(-k / SR * 3))
    prev = n
add(10 * BAR, crash, 0.7)
add((BARS - 1) * BAR, crash, 0.6)
add((BARS - 1) * BAR, kick(), 1.0)
for m in [48, 60, 64, 67, 72]:
    add((BARS - 1) * BAR, tone(midi(m), BAR * 1.2, SAW, attack=0.01, decay=1.2), 0.12)

# normaliza com uma saturação suave e salva
peak = max(max(abs(x) for x in L), max(abs(x) for x in R)) or 1.0
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audio", "musica", "trilha_trailer_original.wav")
os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    frames = bytearray()
    for a, b in zip(L, R):
        frames += struct.pack("<hh", int(math.tanh(1.3 * a / peak) / math.tanh(1.3) * 30000),
                              int(math.tanh(1.3 * b / peak) / math.tanh(1.3) * 30000))
    w.writeframes(bytes(frames))
print("pronto:", out, f"({N / SR:.1f} s)")
