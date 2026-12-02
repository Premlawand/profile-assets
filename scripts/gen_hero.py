"""Animated hero: portrait emerges from darkness top-down, then the name types out.

Usage: python scripts/gen_hero.py <portrait-dark.png> <out.svg>
"""
import base64
import sys

import cv2
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
NAME = "Prem Lawand"
ROLE = "CYBERSECURITY TRAINEE · SOC ANALYST L1"

W, H = 860, 500
P = 380                      # portrait box size (photo + headroom)
PX, PY = (W - P) / 2, 8
NAME_Y, ROLE_Y = 420, 458
FS = 34                      # name font size
CH = FS * 0.6                # monospace advance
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
# 3. typing: clip width grows one character at a time
n = len(NAME)
steps = [(0, 0), (3.0, 0)]
for i in range(1, n + 1):
    steps.append((3.0 + i * 0.16, round(i * CH + 2, 1)))
steps += [(10.6, round(n * CH + 2, 1)), (10.7, 0), (12, 0)]
typ_t = ";".join(f"{s / T:.4f}" for s, _ in steps)
typ_v = ";".join(str(v) for _, v in steps)
cur_t = ";".join(f"{s / T:.4f}" for s, _ in steps)
cur_v = ";".join(str(v) for _, v in steps)
# 4. role + badges line fade in
role_t, role_v = kt((0, 0), (5.0, 0), (5.8, 1), (10.6, 1), (11.0, 0), (12, 0))

name_w = n * CH
nx = (W - name_w) / 2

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
  <clipPath id="typing"><rect x="{nx - 1:.1f}" y="{NAME_Y - FS}" width="0" height="{FS + 12}">
    <animate attributeName="width" values="{typ_v}" keyTimes="{typ_t}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>
  </rect></clipPath>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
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

<!-- name typing -->
<g clip-path="url(#typing)">
  <text x="{nx:.1f}" y="{NAME_Y}" font-family="Consolas,'Courier New',monospace" font-size="{FS}" font-weight="700"
        fill="#ff79c6" filter="url(#glow)" textLength="{name_w:.1f}" lengthAdjust="spacingAndGlyphs">{NAME}</text>
</g>
<rect y="{NAME_Y - FS + 6}" width="14" height="{FS - 4}" fill="#ff79c6">
  <animate attributeName="x" values="{';'.join(f'{nx + float(v):.1f}' for v in cur_v.split(';'))}" keyTimes="{cur_t}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="1;0;1" dur="0.9s" calcMode="discrete" repeatCount="indefinite"/>
</rect>

<!-- role -->
<text x="{W / 2}" y="{ROLE_Y}" text-anchor="middle" font-family="'Segoe UI','Trebuchet MS',Arial,sans-serif" font-size="15"
      font-weight="700" letter-spacing="3" fill="#7df9ff" opacity="0">{ROLE}
  <animate attributeName="opacity" values="{role_v}" keyTimes="{role_t}" dur="{T}s" repeatCount="indefinite"/>
</text>
</svg>
"""
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB")
