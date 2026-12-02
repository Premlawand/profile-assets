"""Animated hero: portrait emerges from darkness top-down, then the name types out.

Usage: python scripts/gen_hero.py <portrait-dark.png> <out.svg>
"""
import base64
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import SANS, SERIF, font_css  # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
NAME = "Prem Lawand"
ROLE = "CYBERSECURITY TRAINEE · SOC ANALYST L1"

W, H = 860, 500
P = 380                      # portrait box size (photo + headroom)
PX, PY = (W - P) / 2, 8
NAME_Y, ROLE_Y = 428, 466
FS = 48                      # name font size
NAME_W = 300                 # name width (fixed via textLength)
T = 12.0                     # loop length in seconds

src = cv2.imread(SRC).astype(np.float32)
# background colour taken from the portrait's corner so the edges blend
bgc = src[4, 4].copy()
# give the photo headroom: put it on a larger canvas (bottom-aligned) and feather its top/side edges
S = src.shape[0]
C = int(S * 1.32)
canvas = np.zeros((C, C, 3), np.float32) + bgc
ramp = S * 0.16
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
m = np.clip(yy / ramp, 0, 1) * np.clip(xx / ramp, 0, 1) * np.clip((S - 1 - xx) / ramp, 0, 1)
m = (m * m * (3 - 2 * m))[..., None]
x0, y0 = (C - S) // 2, C - S
canvas[y0:, x0:x0 + S] = src * m + bgc * (1 - m)
small = cv2.resize(canvas, (P * 2, P * 2), interpolation=cv2.INTER_AREA)
small += np.random.default_rng(1).normal(0, 1.1, small.shape).astype(np.float32)  # dither: no banding rings
img = small.clip(0, 255).astype(np.uint8)
ok, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 94])
b64 = base64.b64encode(jpg.tobytes()).decode()
b, g, r = [int(x) for x in img[4, 4]]
BG = f"#{r:02x}{g:02x}{b:02x}"


def kt(*pairs):
    """keyTimes/values from (seconds, value) pairs over the loop."""
    times = ";".join(f"{min(1.0, s / T):.4f}" for s, _ in pairs)
    vals = ";".join(str(v) for _, v in pairs)
    return times, vals


# 1. reveal: a soft light edge sweeps from above the head to below the chest
rev_t, rev_v = kt((0, -P), (0.4, -P), (3.2, P * 0.15), (10.6, P * 0.15), (11.4, -P), (12, -P))
# 2. brightness lift while revealing
dim_t, dim_v = kt((0, 0.85), (0.4, 0.85), (3.4, 0.0), (10.6, 0.0), (11.4, 0.85), (12, 0.85))
# 3. letters appear one by one, an underline grows with them
n = len(NAME)
LETTER_START, LETTER_STEP = 3.0, 0.14
type_end = LETTER_START + n * LETTER_STEP
line_t, line_v = kt((0, 0), (LETTER_START, 0), (type_end, NAME_W), (10.6, NAME_W), (11.0, 0), (12, 0))


def letter_anim(i):
    on = LETTER_START + i * LETTER_STEP
    t, v = kt((0, 0), (on, 0), (on + 0.25, 1), (10.6, 1), (11.0, 0), (12, 0))
    return f'<animate attributeName="fill-opacity" values="{v}" keyTimes="{t}" dur="{T}s" repeatCount="indefinite"/>'


letters = "".join(
    f'<tspan fill-opacity="0">{ch if ch != " " else "&#160;"}{letter_anim(i)}</tspan>' for i, ch in enumerate(NAME)
)
# 4. role + badges line fade in
role_t, role_v = kt((0, 0), (5.0, 0), (5.8, 1), (10.6, 1), (11.0, 0), (12, 0))

nx = (W - NAME_W) / 2

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME} — {ROLE.title()}">
<defs>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#ff79c6"/><stop offset="0.5" stop-color="#bd93f9"/><stop offset="1" stop-color="#7df9ff"/>
  </linearGradient>
  <radialGradient id="soft" cx="50%" cy="55%" r="52%">
    <stop offset="0.7" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
  </radialGradient>
  <linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff"/><stop offset="0.72" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
  </linearGradient>
  <mask id="vignette" maskUnits="userSpaceOnUse" x="{PX}" y="{PY}" width="{P}" height="{P}">
    <rect x="{PX}" y="{PY}" width="{P}" height="{P}" fill="url(#soft)"/>
  </mask>
  <mask id="reveal" maskUnits="userSpaceOnUse" x="{PX}" y="{PY}" width="{P}" height="{P}">
    <rect x="{PX}" y="{PY}" width="{P}" height="{P * 1.3}" fill="url(#sweep)">
      <animate attributeName="y" values="{';'.join(str(PY + float(v)) for v in rev_v.split(';'))}" keyTimes="{rev_t}" dur="{T}s" repeatCount="indefinite"/>
    </rect>
  </mask>
  <linearGradient id="nameFill" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffe9a8"/><stop offset="0.5" stop-color="#ff9bd6"/><stop offset="1" stop-color="#c9a8ff"/>
  </linearGradient>
  <style>{font_css("playfair-700", "inter-600")}</style>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>

<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" fill="{BG}" stroke="url(#edge)" stroke-width="2"/>

<!-- portrait: vignette mask + top-down reveal mask + fading dimmer -->
<g mask="url(#vignette)">
  <g mask="url(#reveal)">
    <image x="{PX}" y="{PY}" width="{P}" height="{P}" href="data:image/jpeg;base64,{b64}" xlink:href="data:image/jpeg;base64,{b64}"/>
    <rect x="{PX}" y="{PY}" width="{P}" height="{P}" fill="{BG}" opacity="0.85">
      <animate attributeName="opacity" values="{dim_v}" keyTimes="{dim_t}" dur="{T}s" repeatCount="indefinite"/>
    </rect>
  </g>
</g>

<!-- name: letters fade in one by one -->
<text x="{W / 2}" y="{NAME_Y}" text-anchor="middle" font-family="{SERIF}" font-size="{FS}" font-weight="700"
      fill="url(#nameFill)" filter="url(#glow)" textLength="{NAME_W}" lengthAdjust="spacingAndGlyphs">{letters}</text>
<rect x="{nx}" y="{NAME_Y + 12}" width="0" height="2" rx="1" fill="url(#nameFill)">
  <animate attributeName="width" values="{line_v}" keyTimes="{line_t}" dur="{T}s" repeatCount="indefinite"/>
</rect>

<!-- role -->
<text x="{W / 2}" y="{ROLE_Y}" text-anchor="middle" font-family="{SANS}" font-size="14"
      font-weight="600" letter-spacing="4" fill="#7df9ff" opacity="0">{ROLE}
  <animate attributeName="opacity" values="{role_v}" keyTimes="{role_t}" dur="{T}s" repeatCount="indefinite"/>
</text>
</svg>
"""
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB")
