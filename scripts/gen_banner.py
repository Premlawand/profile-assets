"""Generate the synthwave profile banner (assets/banner-synthwave.svg).

Usage: python scripts/gen_banner.py <avatar.png> <out.svg>
The avatar is embedded as base64 so GitHub's image proxy can render it.
"""
import base64
import random
import sys

AVATAR, OUT = sys.argv[1], sys.argv[2]
W, H = 1200, 400
HORIZON = 262
SUN_X, SUN_Y, SUN_R = 925, 238, 128
NAME = "Prem Lawand"
ROLE = "CYBERSECURITY TRAINEE  ·  SOC ANALYST L1"
TAG = "github.com/Premlawand"

avatar_b64 = base64.b64encode(open(AVATAR, "rb").read()).decode()
rnd = random.Random(7)

stars = []
for _ in range(70):
    x, y = rnd.uniform(0, W), rnd.uniform(0, HORIZON - 30)
    r = rnd.choice([0.7, 0.9, 1.1, 1.4])
    dur = rnd.uniform(2.0, 5.0)
    begin = rnd.uniform(0, 4)
    stars.append(
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff">'
        f'<animate attributeName="opacity" values="0.15;1;0.15" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
    )

# Sun stripes: horizontal gaps that get taller toward the bottom
stripes = []
for i in range(7):
    y = SUN_Y + 18 + i * 17
    h = 2 + i * 1.6
    stripes.append(f'<rect x="{SUN_X - SUN_R}" y="{y:.1f}" width="{2 * SUN_R}" height="{h:.1f}" fill="black"/>')

# Perspective floor grid
N = 9
floor_h = H - HORIZON
ys = [HORIZON + floor_h * (k / N) ** 2 for k in range(N + 1)]
hlines = []
for k in range(N):
    y0, y1 = ys[k], ys[k + 1]
    hlines.append(
        f'<line x1="0" x2="{W}" y1="{y0:.1f}" y2="{y0:.1f}">'
        f'<animate attributeName="y1" values="{y0:.1f};{y1:.1f}" dur="1.6s" repeatCount="indefinite"/>'
        f'<animate attributeName="y2" values="{y0:.1f};{y1:.1f}" dur="1.6s" repeatCount="indefinite"/></line>'
    )
vp_x = W / 2
vlines = []
for i in range(-14, 15):
    xb = vp_x + i * 110
    vlines.append(f'<line x1="{vp_x + i * 14:.1f}" y1="{HORIZON}" x2="{xb:.1f}" y2="{H}"/>')

mountains_back = "0,262 70,226 140,244 230,196 320,238 400,214 470,246 560,226 640,250 1200,262 1200,262"
mountains_front = "0,262 40,248 110,236 180,252 260,230 340,256 420,240 500,262"
mountains_right = "1010,262 1060,232 1110,246 1160,220 1200,236 1200,262"

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME} — {ROLE.title()}">
<defs>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#07030f"/>
    <stop offset="0.45" stop-color="#1d0a35"/>
    <stop offset="0.78" stop-color="#4a1260"/>
    <stop offset="1" stop-color="#8a2c84"/>
  </linearGradient>
  <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2a0b3d"/>
    <stop offset="1" stop-color="#07030f"/>
  </linearGradient>
  <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffe680"/>
    <stop offset="0.45" stop-color="#ff7ac6"/>
    <stop offset="1" stop-color="#9b3cf0"/>
  </linearGradient>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffe680"/>
    <stop offset="0.45" stop-color="#ff79c6"/>
    <stop offset="1" stop-color="#bd93f9"/>
  </linearGradient>
  <linearGradient id="grid" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ff79c6" stop-opacity="0.95"/>
    <stop offset="1" stop-color="#bd93f9" stop-opacity="0.35"/>
  </linearGradient>
  <mask id="sunMask">
    <rect x="0" y="0" width="{W}" height="{H}" fill="white"/>
    {''.join(stripes)}
  </mask>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="22"/>
  </filter>
  <filter id="neon" x="-10%" y="-40%" width="120%" height="180%">
    <feGaussianBlur in="SourceGraphic" stdDeviation="5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="avatarClip"><circle cx="{SUN_X}" cy="{SUN_Y - 6}" r="84"/></clipPath>
  <clipPath id="aboveHorizon"><rect x="0" y="0" width="{W}" height="{HORIZON}"/></clipPath>
</defs>

<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <g>{''.join(stars)}</g>

  <!-- sun -->
  <g clip-path="url(#aboveHorizon)">
    <circle cx="{SUN_X}" cy="{SUN_Y}" r="{SUN_R + 30}" fill="#ff5fb7" opacity="0.45" filter="url(#glow)">
      <animate attributeName="opacity" values="0.35;0.6;0.35" dur="4s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{SUN_X}" cy="{SUN_Y}" r="{SUN_R}" fill="url(#sun)" mask="url(#sunMask)"/>
  </g>

  <!-- mountains -->
  <polygon points="{mountains_back}" fill="#2b0f44" stroke="#ff79c6" stroke-opacity="0.35" stroke-width="1.5"/>
  <polygon points="{mountains_front}" fill="#1a0830"/>
  <polygon points="{mountains_right}" fill="#1a0830" stroke="#bd93f9" stroke-opacity="0.35" stroke-width="1.2"/>

  <!-- floor -->
  <rect x="0" y="{HORIZON}" width="{W}" height="{floor_h}" fill="url(#floor)"/>
  <g stroke="url(#grid)" stroke-width="1.6">{''.join(vlines)}{''.join(hlines)}</g>
  <line x1="0" y1="{HORIZON}" x2="{W}" y2="{HORIZON}" stroke="#ff9bd6" stroke-width="2.5" filter="url(#neon)"/>

  <!-- avatar in the sun -->
  <circle cx="{SUN_X}" cy="{SUN_Y - 6}" r="90" fill="#0b0518" stroke="#ff79c6" stroke-width="4" filter="url(#neon)"/>
  <image x="{SUN_X - 84}" y="{SUN_Y - 90}" width="168" height="168" clip-path="url(#avatarClip)" href="data:image/png;base64,{avatar_b64}" xlink:href="data:image/png;base64,{avatar_b64}"/>

  <!-- text -->
  <g font-family="'Trebuchet MS','Segoe UI',Arial,sans-serif">
    <text x="72" y="148" font-size="80" font-weight="700" font-style="italic" fill="url(#name)" filter="url(#neon)" letter-spacing="1">{NAME}</text>
    <text x="76" y="192" font-size="20" font-weight="700" fill="#7df9ff" letter-spacing="3" opacity="0.95">{ROLE}</text>
  </g>
  <g transform="translate(76 214)">
    <rect width="262" height="30" rx="15" fill="#0b0518" fill-opacity="0.7" stroke="#ff79c6" stroke-opacity="0.8"/>
    <text x="16" y="20" font-family="Consolas,'Courier New',monospace" font-size="14" fill="#ffb8e0">&#9656; {TAG}</text>
  </g>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="none" stroke="#ff79c6" stroke-opacity="0.35" stroke-width="2"/>
</svg>
"""
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB")
