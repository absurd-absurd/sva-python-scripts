"""Chapter 2's synthesised sounds (numpy), with Chapter 1's loop helpers (tools/make_sounds.py).

    python make_ch2_sounds.py      -> RESEARCH_PROJECT_2/export/sounds/*.wav

  underwater_loop   pressure in the ears: a deep muffled rumble that swells slowly, a faint fizz on top
  breath_loop       the thing in the basin breathing: a long low rattling inhale, a held beat, a sigh out
  hunter_loop       a dry clicking rattle (rides along with the hunter, unreal/hunter_rig.py)
Real sound design (2026-12-14), used by the HUD (tools/make_ch2_hud.py) in place of Chapter 1's dry-land sounds:
  step_silt_1..3    footsteps in silt: a soft heavy thump, a muffled crunch of grit, a puff of settling
  cas_breath_loop   Cas's own breathing, muffled as if through water in the ears, each breath out a burst of bubbles
  score_loop        the score: a low drone on D with a slow sour cluster above it and a far-off moan now and then
  current_loop      the water moving past: a slow low swirl (in place of Chapter 1's wind)
  sting             the hunter's light finding you: a swelling dissonant groan with a bubble rush
  whisper           the figure moving on: a breathy whisper, too low to make out
Every loop repeats without a click (see make_sounds.py).
"""
import os

import numpy as np

RP1_TOOL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "RESEARCH_PROJECT_1", "tools", "make_sounds.py")
ns = {"__name__": "ch1_sounds", "__file__": RP1_TOOL}
exec(open(RP1_TOOL, encoding="utf-8").read(), ns)
ns["OUT"] = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "export", "sounds")
SR, shaped_noise, slow_env, save, stereo_wide, band = ns["SR"], ns["shaped_noise"], ns["slow_env"], ns["save"], ns["stereo_wide"], ns["band"]
rng = np.random.default_rng(2001)


def underwater_loop(seconds=40):
    n = SR * seconds
    low = shaped_noise(n, 18, 260, tilt=-1.6)
    swell = slow_env(n, seconds, 4, lo_cyc=1, hi_cyc=5, floor=0.45)
    fizz = shaped_noise(n, 2500, 7000, tilt=-0.5) * 0.04 * slow_env(n, seconds, 3, lo_cyc=2, hi_cyc=9, floor=0.2)
    return stereo_wide(low * swell + fizz)


def breath_loop(seconds=12):
    """One breath, 12 s: in for 4.5 s, hold, out for 5 s; low and rattling."""
    n = SR * seconds
    t = np.arange(n) / SR
    env = np.where(t < 4.5, np.sin(np.pi * t / 9.0) ** 2,                                    # swell in
          np.where(t < 6.0, 1.0, np.clip(np.cos(np.pi * (t - 6.0) / 12.0) ** 2, 0, 1)))       # hold, sigh out
    env *= np.clip(1.0 - np.maximum(0, t - 11.0), 0, 1)                                      # back to silence at the loop
    body = shaped_noise(n, 30, 420, tilt=-1.2)
    rattle = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * (11 + 3 * env) * t))                   # a wet flutter in it
    return stereo_wide(body * env * rattle)


def hunter_loop(seconds=8):
    n = SR * seconds
    out = np.zeros(n)
    click = shaped_noise(int(SR * 0.012), 900, 5000, tilt=0.0) * np.hanning(int(SR * 0.012))
    t = 0.3
    while t < seconds - 0.2:
        burst = rng.integers(3, 9)
        for k in range(burst):
            i = int((t + k * rng.uniform(0.03, 0.06)) * SR)
            if i + len(click) < n:
                out[i:i + len(click)] += click * rng.uniform(0.5, 1.0)
        t += rng.uniform(0.6, 1.6)
    return stereo_wide(out + shaped_noise(n, 40, 180, tilt=-1.0) * 0.08)


def muffle(x, hi=700):
    """Heard through water: the top cut away."""
    return band(x, 25, hi, soft=0.35)


def bubble(f0, dur=0.05):
    """One bubble: a short sine whose pitch rises as it decays (the Minnaert ring)."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = f0 * (1 + 2.5 * t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7 / dur)


def bubbles(n, start, count, spread, lo=300, hi=1100):
    out = np.zeros(n)
    for _ in range(count):
        b = bubble(rng.uniform(lo, hi), rng.uniform(0.03, 0.09)) * rng.uniform(0.3, 1.0)
        i = int(start + rng.uniform(0, spread) * SR)
        ns_add(out, b, i)
    return out


def ns_add(dst, src, i):
    ns["add_wrapped"](dst, src, i)


def step_silt(k):
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (52 + 10 * k) * t) * np.exp(-t * 14) * 0.9                 # the weight landing
    crunch = shaped_noise(n, 300, 2600, tilt=-0.6) * np.exp(-t * 30) * 0.35                # grit under the boot
    puff = shaped_noise(n, 60, 500, tilt=-1.4) * np.clip(t / 0.08, 0, 1) * np.exp(-t * 4) * 0.5   # silt settling
    x = muffle(thump + crunch + puff, 1400)
    return stereo_wide(x * np.clip(1 - t / 0.9, 0, 1))


def cas_breath_loop(seconds=8):
    """In through the nose (2.6 s, a muffled hiss), a held beat, out (2.4 s) as a rush of bubbles."""
    n = SR * seconds
    t = np.arange(n) / SR
    inhale = shaped_noise(n, 150, 1800, tilt=-0.8) * np.where(t < 2.6, np.clip(np.sin(np.pi * t / 2.6), 0, 1) ** 1.5, 0) * 0.5
    out_env = np.where((t > 3.4) & (t < 5.8), np.sin(np.pi * (t - 3.4) / 2.4), 0)
    exhale = shaped_noise(n, 80, 900, tilt=-1.2) * out_env * 0.35
    bub = bubbles(n, int(3.5 * SR), 90, 2.2, 250, 900) * 0.5
    bub += bubbles(n, int(5.2 * SR), 25, 0.9, 500, 1400) * 0.25                            # the last few, smaller
    return stereo_wide(muffle(inhale + exhale, 900) + band(bub, 150, 2500))


def score_loop(seconds=64):
    """D1 drone with its fifth; above it a cluster (F, F#, G) that swells and fades; a far moan twice a loop."""
    n = SR * seconds
    t = np.arange(n) / SR
    whole = lambda f: round(f * seconds) / seconds              # a whole number of cycles per loop: no click at the seam
    d = 36.71
    drone = sum(a * np.sin(2 * np.pi * whole(f) * t + rng.uniform(0, 6)) for f, a in ((d, 1.0), (d * 1.004, 0.7), (d * 1.5, 0.35), (d * 2.0, 0.25)))
    drone *= 0.65 + 0.35 * np.sin(2 * np.pi * t / seconds * 2) ** 2
    pad = np.zeros(n)
    for f, cyc in ((174.6, 1), (185.0, 2), (196.0, 3)):                                   # F3, F#3, G3: rubbing
        env = np.sin(np.pi * ((t / seconds * cyc) % 1.0)) ** 3
        pad += np.sin(2 * np.pi * whole(f) * t + 0.3 * np.sin(2 * np.pi * 0.25 * t)) * env
    pad = band(pad, 100, 600) * 0.18
    moan = np.zeros(n)
    for start in (14.0, 45.0):
        m = int(SR * 6)
        tm = np.arange(m) / SR
        f = 220 * (1 - 0.25 * tm / 6) + 8 * np.sin(2 * np.pi * 0.7 * tm)
        mm = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * tm / 6) ** 2
        ns_add(moan, mm, int(start * SR))
    moan = band(moan, 120, 700) * 0.12
    swell = shaped_noise(n, 30, 200, tilt=-1.5) * slow_env(n, seconds, 3, 1, 4, 0.2) * 0.25
    return stereo_wide(drone * 0.5 + pad + moan + swell, delay_ms=17)


def current_loop(seconds=40):
    n = SR * seconds
    low = shaped_noise(n, 30, 420, tilt=-1.3)
    swirl = slow_env(n, seconds, 5, 2, 9, 0.25)
    return stereo_wide(muffle(low * swirl, 500), delay_ms=23)


def sting():
    n = int(SR * 3.2)
    t = np.arange(n) / SR
    env = np.clip(t / 0.6, 0, 1) ** 2 * np.exp(-np.clip(t - 0.6, 0, None) * 1.3)
    groan = sum(np.sin(2 * np.pi * f * (1 - 0.06 * t) * t) for f in (73.4, 77.8, 110.0, 116.5)) * env
    rush = bubbles(n, 0, 160, 1.6, 200, 1200) * 0.4
    return stereo_wide(band(groan, 40, 900) + band(rush, 150, 2500) * np.clip(1 - t / 2.0, 0, 1))


def whisper():
    """Breath shaped through a few vowel bands that slide, like words you can't make out."""
    n = int(SR * 2.4)
    t = np.arange(n) / SR
    air = shaped_noise(n, 300, 5000, tilt=-0.4)
    out = np.zeros(n)
    for f0, f1 in ((700, 400), (1200, 2100), (2500, 2300)):
        out += band(air, min(f0, f1) * 0.8, max(f0, f1) * 1.2, soft=0.15)
    syl = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 2.3 * t)) ** 2
    env = np.sin(np.pi * t / 2.4) ** 2
    return stereo_wide(muffle(out * syl * env, 2200))


if __name__ == "__main__":
    for k in range(3):
        save(f"ch2_step_silt_{k + 1}", step_silt(k))
    save("ch2_cas_breath_loop", cas_breath_loop())
    save("ch2_score_loop", score_loop())
    save("ch2_current_loop", current_loop())
    save("ch2_sting", sting())
    save("ch2_whisper", whisper())
    save("ch2_underwater_loop", underwater_loop())
    save("ch2_breath_loop", breath_loop())
    save("ch2_hunter_loop", hunter_loop())
    print("wrote", ns["OUT"])
