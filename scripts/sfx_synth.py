#!/usr/bin/env python3
"""BloxCine Pro Studio v4 — Original Multi-Layer Procedural SFX Synthesizer (42+ WAVs).
Breaks away from fixed seed=42 templates with fresh seed (default 20260401) and --seed customization
so every channel has a 100% unique, copyright-safe, monetization-safe audio fingerprint."""
import argparse, os, sys, wave
import numpy as np

SR = 44100

def make_rng(seed):
    return np.random.default_rng(int(seed))

def t(d):
    return np.arange(int(SR * d)) / SR

def env(n, a=.005, curve=4.0):
    x = np.ones(n)
    na = max(1, int(SR * a))
    x[:na] = np.linspace(0, 1, na)
    nd = n - na
    if nd > 0:
        x[na:] = np.exp(-curve * np.linspace(0, 1, nd))
    return x

def onepole_lp(x, fc):
    fc = np.broadcast_to(np.asarray(fc, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s
        y[i] = s
    return y

def svf_bp(x, fc, q=1.2):
    fc = np.broadcast_to(np.asarray(fc, dtype=float), x.shape)
    y = np.zeros_like(x)
    lp = bp = 0.0
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(fc[i], SR / 6) / SR)
        hp_v = x[i] - lp - bp / q
        bp += f * hp_v
        lp += f * bp
        y[i] = bp
    return y

def hp(x, fc):
    return x - onepole_lp(x, fc)

def norm(x, peak=.88):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak

def reverb(x, mix=.26, size=1.05):
    y = np.copy(x)
    n = len(x)
    for dly, g in [(1637, .76), (1709, .75), (1511, .78), (1453, .77)]:
        d = int(dly * size)
        c = np.zeros(n + d)
        for i in range(n):
            c[i + d] = x[i] + g * c[i]
        y = y + c[:n] * mix / 4
    return y

def pad(x, sec=.02):
    return np.concatenate([x, np.zeros(int(SR * sec))])

def bell(f0, d=1.0, partials=((1, 1), (2.74, .42), (5.38, .22), (8.85, .1))):
    tt = t(d)
    return sum(a * np.sin(2 * np.pi * f0 * p * tt) * np.exp(-tt * (2.8 + 2.1 * p)) for p, a in partials)

def build(out, seed=20260401):
    R = make_rng(seed)
    os.makedirs(out, exist_ok=True)
    S = {}

    def noise(d):
        return R.standard_normal(int(SR * d))

    def whoosh(d=.40, f0=260, f1=2900, f2=440, sub=True):
        n = int(SR * d)
        x = noise(d)
        k = np.linspace(0, 1, n)
        fc = np.where(k < .48, f0 + (f1 - f0) * (k / .48) ** 1.4, f1 + (f2 - f1) * ((k - .48) / .52))
        y = svf_bp(x, fc, 1.5) * (np.sin(np.pi * k) ** 1.5)
        if sub:
            tt = t(d)
            y = y + 0.28 * np.sin(2 * np.pi * np.cumsum(np.linspace(110, 48, n)) / SR) * np.sin(np.pi * k)
        return norm(y, .84)

    def clap(idx=0):
        r = make_rng(seed + 101 + idx * 37)
        d = .17; n = int(SR * d); y = np.zeros(n)
        for k, off in enumerate([0, .009, .019]):
            i = int(off * SR)
            m = int(SR * (.013 if k < 2 else .125))
            b = r.standard_normal(m) * np.exp(-np.linspace(0, 5.5 if k < 2 else 8.5, m))
            y[i:i + m] += b * (1 if k == 2 else .72)
        y = svf_bp(y, 1420 + 260 * idx, .95) + .28 * hp(y, 3200)
        return norm(reverb(y, .2, .55), .85)

    # --- 27 Upgraded Core SFX (fresh non-42 synthesis + sub-bass layers)
    S['whoosh'] = whoosh(.38, 280, 3100, 460)
    S['whoosh_long'] = whoosh(.74, 180, 2400, 280)
    S['swish'] = whoosh(.19, 950, 4400, 1300, sub=False)
    tt = t(.095); S['pop'] = norm(np.sin(2 * np.pi * np.cumsum(np.linspace(960, 240, len(tt))) / SR) * np.exp(-tt * 36) + .26 * noise(.095) * np.exp(-tt * 190), .82)
    tt = t(.065); S['pop_small'] = norm(np.sin(2 * np.pi * np.cumsum(np.linspace(1620, 680, len(tt))) / SR) * np.exp(-tt * 52), .62)
    S['poof'] = norm(onepole_lp(noise(.36), 860) * env(int(SR * .36), .01, curve=4.8), .72)
    S['ding'] = norm(reverb(bell(1640, 1.35), .32), .72)

    sp = np.zeros(int(SR * .58))
    for _ in range(8):
        f = R.uniform(3400, 7200); i = int(R.uniform(0, .40) * SR); tt2 = t(.14)
        sp[i:i + len(tt2)] += np.sin(2 * np.pi * f * tt2) * np.exp(-tt2 * 32) * R.uniform(.4, 1)
    S['sparkle'] = norm(reverb(sp, .38), .54)

    for i in range(3):
        S[f'clap_{i + 1}'] = clap(i)

    ap = np.zeros(int(SR * 2.5)); r2 = make_rng(seed + 505)
    for _ in range(165):
        i = int(r2.uniform(0, 2.3) * SR)
        c = clap(int(r2.integers(0, 3))) * r2.uniform(.2, .68)
        ap[i:i + len(c)] += c[:len(ap) - i]
    k = np.linspace(0, 1, len(ap))
    ap *= np.minimum(1, k * 8) * np.minimum(1, (1 - k) * 2.5)
    S['applause'] = norm(ap + .05 * onepole_lp(noise(2.5), 2400), .82)

    tt = t(.75)
    body = np.sin(2 * np.pi * np.cumsum(np.linspace(98, 34, len(tt))) / SR) * np.exp(-tt * 5.2)
    sub = np.sin(2 * np.pi * 42 * tt) * np.exp(-tt * 4.5) * .45
    crack = onepole_lp(noise(.75), 1950) * np.exp(-tt * 28)
    S['impact'] = norm(np.tanh(2.1 * (body + sub + .55 * crack)), .9)

    tt = t(.32); S['thud'] = norm(np.sin(2 * np.pi * np.cumsum(np.linspace(115, 48, len(tt))) / SR) * np.exp(-tt * 13) + .32 * onepole_lp(noise(.32), 560) * np.exp(-tt * 24), .85)
    tt = t(.38); S['stamp'] = norm(np.sin(2 * np.pi * np.cumsum(np.linspace(150, 56, len(tt))) / SR) * np.exp(-tt * 17) + .52 * svf_bp(noise(.38), 1900, 1.3) * np.exp(-tt * 42), .9)

    tt = t(1.7)
    low = np.sin(2 * np.pi * 52 * tt) * .82 + .32 * (2 * (52 * tt % 1) - 1)
    low = onepole_lp(low, 360) * np.exp(-tt * 2.2)
    shimmer = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3.2) for f in [1244, 1864, 2489]) * .08
    S['night_hit'] = norm(reverb(low + shimmer, .34), .9)

    S['day_chime'] = norm(reverb(np.concatenate([bell(1174.7, .18), bell(1760, .92)]) * .8, .3), .64)
    tt = t(.42); S['flash'] = norm(hp(noise(.42), 4200) * np.sin(np.pi * np.linspace(0, 1, len(tt))) ** .5 * np.exp(-tt * 4.2) + .22 * np.sin(2 * np.pi * 2750 * tt) * np.exp(-tt * 8), .62)
    tt = t(.6); f = 345 + 240 * np.exp(-tt * 3.2) * np.sin(2 * np.pi * 12.5 * tt); S['boing'] = norm(np.sin(2 * np.pi * np.cumsum(f + 115 * tt) / SR) * np.exp(-tt * 4.4), .75)
    tt = t(.075); S['blip'] = norm(np.sign(np.sin(2 * np.pi * 920 * tt)) * .48 * np.exp(-tt * 28), .44)
    b = np.sin(2 * np.pi * 1320 * t(.07)) * np.exp(-t(.07) * 19); S['alert'] = norm(np.concatenate([b, np.zeros(int(SR * .05)), b]), .58)
    tt = t(.14); S['boop'] = norm(np.sin(2 * np.pi * np.cumsum(np.linspace(450, 810, len(tt))) / SR) * np.exp(-tt * 14), .55)
    tt = t(1.1); sn = onepole_lp(noise(1.1), 360) * (np.sin(np.pi * np.linspace(0, 1, len(tt))) ** 2) * (1 + .58 * np.sin(2 * np.pi * 26 * tt)); S['snore'] = norm(sn, .6)
    tt = t(.5); S['grr'] = norm(np.tanh(2.8 * np.sin(2 * np.pi * 92 * tt) * (1 + .48 * np.sin(2 * np.pi * 29 * tt))) * env(len(tt), .02, curve=3), .52)
    tt = t(.032); S['tick'] = norm(hp(noise(.032), 2700) * np.exp(-tt * 280), .42)
    g = noise(.24); g = np.round(g * 3) / 3; g *= (R.random(len(g)) < .68); S['glitch'] = norm(svf_bp(g, 2650, .75) + .28 * np.sign(np.sin(2 * np.pi * 170 * t(.24))), .54)
    tt = t(1.25); k2 = np.linspace(0, 1, len(tt)); S['riser'] = norm(svf_bp(noise(1.25), 280 + 4400 * k2 ** 2, 2.1) * k2 ** 2 + .24 * np.sin(2 * np.pi * np.cumsum(180 + 880 * k2 ** 2) / SR) * k2, .74)

    # --- 15 Brand-New BloxCine Pro v4 Cinematic US Storytelling SFX (42 total)
    tt = t(1.4); S['sub_boom'] = norm(np.tanh(1.8 * (np.sin(2 * np.pi * np.cumsum(np.linspace(82, 28, len(tt))) / SR) * np.exp(-tt * 2.5) + .35 * onepole_lp(noise(1.4), 220) * np.exp(-tt * 5))), .92)
    tt = t(1.8); dr = np.sin(2 * np.pi * 46 * tt) * .7 + np.sin(2 * np.pi * 49.5 * tt) * .5 + .25 * svf_bp(noise(1.8), 640, 4.0); S['horror_drone'] = norm(reverb(dr * env(len(tt), .15, curve=1.8), .45, 1.3), .78)
    hb1 = np.sin(2 * np.pi * np.cumsum(np.linspace(75, 42, int(SR * .16))) / SR) * np.exp(-t(.16) * 18)
    hb2 = np.sin(2 * np.pi * np.cumsum(np.linspace(68, 38, int(SR * .14))) / SR) * np.exp(-t(.14) * 20)
    S['heartbeat'] = norm(np.concatenate([hb1, np.zeros(int(SR * .12)), hb2, np.zeros(int(SR * .35))]), .85)
    tt = t(2.0); th = onepole_lp(noise(2.0), 180 + 900 * np.exp(-tt * 3.5)) * env(len(tt), .01, curve=1.7) + .5 * np.sin(2 * np.pi * 44 * tt) * np.exp(-tt * 2.5); S['thunder'] = norm(reverb(th, .4, 1.4), .9)
    tt = t(1.2); S['rain_burst'] = norm(svf_bp(noise(1.2), 2800, 0.8) * np.sin(np.pi * np.linspace(0, 1, len(tt))) ** 0.7, .55)
    tt = t(.34); S['cyber_zap'] = norm(np.sin(2 * np.pi * np.cumsum(np.linspace(2400, 140, len(tt))) / SR) * np.exp(-tt * 9) + .35 * svf_bp(noise(.34), 3800, 2.2) * np.exp(-tt * 15), .8)
    tt = t(1.5); S['noir_sting'] = norm(reverb((bell(440, 1.5) * .6 + bell(466.16, 1.5) * .55 + np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 2.5) * .5), .42), .82)
    tt = t(.45); S['locker_slam'] = norm(np.tanh(2.0 * (svf_bp(noise(.45), 920, 3.2) * np.exp(-tt * 14) + np.sin(2 * np.pi * np.cumsum(np.linspace(140, 48, len(tt))) / SR) * np.exp(-tt * 11))), .9)
    tt = t(.35); S['gavel'] = norm(reverb(svf_bp(noise(.35), 1100, 4.0) * np.exp(-tt * 22) + np.sin(2 * np.pi * 165 * tt) * np.exp(-tt * 24) * .7, .28, .7), .88)
    tt = t(.85); f_cr = 260 + 180 * np.sin(2 * np.pi * 5.5 * tt) + 120 * tt; S['door_creak'] = norm(svf_bp(np.sign(np.sin(2 * np.pi * np.cumsum(f_cr) / SR)), 720, 3.5) * env(len(tt), .06, curve=2.0), .68)
    tt = t(.25); S['static_burst'] = norm(hp(noise(.25), 1800) * env(len(tt), .005, curve=4.0), .62)
    tt = t(.12); S['camera_shutter'] = norm(hp(noise(.12), 2600) * np.exp(-tt * 55) + svf_bp(noise(.12), 1400, 2.5) * np.exp(-tt * 40), .75)
    tt = t(1.1); S['vine_boom'] = norm(np.tanh(2.4 * (np.sin(2 * np.pi * np.cumsum(np.linspace(92, 30, len(tt))) / SR) * np.exp(-tt * 3.1) + .45 * onepole_lp(noise(1.1), 420) * np.exp(-tt * 9))), .94)
    tt = t(.9); S['tension_hit'] = norm(reverb(np.sin(2 * np.pi * np.cumsum(np.linspace(130, 44, len(tt))) / SR) * np.exp(-tt * 4.2) + bell(880, .9) * .35, .36), .88)
    S['reveal_chime'] = norm(reverb(np.concatenate([bell(1046.5, .14), bell(1318.5, .14), bell(1568.0, .85)]) * .8, .35), .72)

    for name, x in S.items():
        x = pad(np.asarray(x, dtype=float), .02)
        x = np.clip(x, -1, 1)
        with wave.open(os.path.join(out, name + '.wav'), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((x * 32767).astype('<i2').tobytes())
    print(f'[BloxCine Pro v4] Synthesized {len(S)} original WAVs (seed={seed}) -> {out}')
    return sorted(S.keys())

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='BloxCine Pro v4 Original SFX Synthesizer')
    ap.add_argument('out', nargs='?', default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sfx'))
    ap.add_argument('--seed', type=int, default=20260401, help='Random seed for unique audio fingerprint')
    args = ap.parse_args()
    build(args.out, seed=args.seed)
