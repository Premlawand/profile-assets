"""Generate an original, aggressive shonen-style avatar as SVG.

Usage: python scripts/gen_avatar.py <out.svg> [pink|green]
"""
import math
import random
import sys

OUT = sys.argv[1]
THEME = sys.argv[2] if len(sys.argv) > 2 else "pink"

T = {
    "pink": dict(accent="#ff4fb8", accent2="#bd93f9", glow="#ff79c6", iris_hi="#ffe1f4", iris_lo="#9b1b6e",
                 bg0="#2a0b38", bg1="#0b0412", hair0="#3d2c7a", hair1="#1a1236", hair_hi="#b9a2ff"),
    "green": dict(accent="#39d353", accent2="#7df9ff", glow="#39d353", iris_hi="#dbffe3", iris_lo="#0f6b2c",
                  bg0="#0c2e1c", bg1="#03080a", hair0="#2b3d5c", hair1="#10172a", hair_hi="#9fc3ff"),
}[THEME]
A = T["accent"]
rnd = random.Random(11)
CX, CY = 256, 200


def poly(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def mirror(points):
    return [(512 - x, y) for x, y in points]


# --- radial speed lines -------------------------------------------------------
speed = []
for i in range(64):
    a = 2 * math.pi * i / 64 + rnd.uniform(-0.03, 0.03)
    r0, r1 = rnd.uniform(150, 200), 380
    w = rnd.uniform(1, 4)
    speed.append(
        f'<line x1="{CX + math.cos(a) * r0:.1f}" y1="{CY + 40 + math.sin(a) * r0:.1f}" '
        f'x2="{CX + math.cos(a) * r1:.1f}" y2="{CY + 40 + math.sin(a) * r1:.1f}" stroke-width="{w:.1f}"/>'
    )

# --- energy aura (jagged flame ring) -----------------------------------------
aura = []
n = 46
for i in range(n):
    a = 2 * math.pi * i / n
    r = 175 + (60 if i % 2 == 0 else 0) + rnd.uniform(-12, 18)
    aura.append((CX + math.cos(a) * r * 0.95, CY + 30 + math.sin(a) * r))

# --- back hair: big spikes around the top of the head -------------------------
back = []
spikes = 15
for i in range(spikes + 1):
    a = math.radians(180 + 180 * i / spikes)
    if i % 2 == 0:
        outer = rnd.uniform(160, 196)
        a += 0.16  # sweep the tips clockwise for motion
    else:
        outer = rnd.uniform(92, 108)
    back.append((CX + math.cos(a) * outer * 1.08, CY - 10 + math.sin(a) * outer * 0.95))
back = [(118, 300), (104, 250)] + back + [(408, 250), (394, 300), (350, 250), (162, 250)]

# side spikes falling past the ears
side_left = [(186, 186), (128, 262), (176, 236), (150, 312), (194, 262)]
side_right = mirror(side_left)

# --- front bangs: curved, uneven shards over the forehead ------------------
SHARDS = [
    # (base_left, base_right, tip, bend)
    ((176, 150), (210, 158), (170, 262), -18),
    ((198, 146), (232, 152), (208, 240), -14),
    ((222, 140), (256, 148), (236, 226), -10),
    ((246, 140), (280, 146), (272, 232), 12),
    ((268, 144), (302, 150), (304, 224), 14),
    ((292, 148), (330, 158), (340, 258), 18),
    ((214, 142), (246, 146), (256, 200), 6),
]


def shard(bl, br, tip, bend):
    mx1, my1 = (bl[0] + tip[0]) / 2 + bend, (bl[1] + tip[1]) / 2
    mx2, my2 = (br[0] + tip[0]) / 2 + bend, (br[1] + tip[1]) / 2
    return (f'<path d="M{bl[0]},{bl[1]} Q{mx1:.0f},{my1:.0f} {tip[0]},{tip[1]} '
            f'Q{mx2:.0f},{my2:.0f} {br[0]},{br[1]} Z"/>')


bangs_svg = "".join(shard(*sh) for sh in SHARDS)
cap = "M172 214 C164 128 214 96 256 96 C304 96 350 128 340 214 L332 156 L180 156 Z"

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
<defs>
  <radialGradient id="bg" cx="50%" cy="45%" r="70%">
    <stop offset="0" stop-color="{T['bg0']}"/><stop offset="1" stop-color="{T['bg1']}"/>
  </radialGradient>
  <radialGradient id="aura" cx="50%" cy="50%" r="50%">
    <stop offset="0.55" stop-color="{T['glow']}" stop-opacity="0.0"/>
    <stop offset="0.8" stop-color="{T['glow']}" stop-opacity="0.55"/>
    <stop offset="1" stop-color="{T['accent2']}" stop-opacity="0.0"/>
  </radialGradient>
  <linearGradient id="hair" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{T['hair0']}"/><stop offset="1" stop-color="{T['hair1']}"/>
  </linearGradient>
  <linearGradient id="skin" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f3d2bb"/><stop offset="1" stop-color="#dcae92"/>
  </linearGradient>
  <linearGradient id="jacket" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#262033"/><stop offset="1" stop-color="#0e0b16"/>
  </linearGradient>
  <radialGradient id="iris" cx="50%" cy="65%" r="65%">
    <stop offset="0" stop-color="{T['iris_hi']}"/><stop offset="0.45" stop-color="{A}"/><stop offset="1" stop-color="{T['iris_lo']}"/>
  </radialGradient>
  <filter id="blur"><feGaussianBlur stdDeviation="10"/></filter>
  <filter id="soft"><feGaussianBlur stdDeviation="2.2"/></filter>
  <clipPath id="circle"><circle cx="256" cy="256" r="256"/></clipPath>
  <clipPath id="eyeL"><path d="M196 240 L250 256 L246 266 C232 274 212 272 202 262 Z"/></clipPath>
  <clipPath id="eyeR"><path d="M316 240 L262 256 L266 266 C280 274 300 272 310 262 Z"/></clipPath>
</defs>
<g clip-path="url(#circle)">
  <rect width="512" height="512" fill="url(#bg)"/>
  <g stroke="{A}" stroke-opacity="0.16">{''.join(speed)}</g>
  <polygon points="{poly(aura)}" fill="url(#aura)" filter="url(#blur)"/>
  <polygon points="{poly(aura)}" fill="none" stroke="{T['glow']}" stroke-opacity="0.35" stroke-width="2"/>

  <!-- jacket with high collar -->
  <path d="M40 512 C60 420 130 384 196 370 L316 370 C382 384 452 420 472 512 Z" fill="url(#jacket)"/>
  <path d="M256 400 V512" stroke="#07050c" stroke-width="5"/>
  <path d="M256 400 V512" stroke="{A}" stroke-opacity="0.5" stroke-width="1.5"/>
  <polygon points="150,402 206,310 240,352 230,430" fill="#1c1728" stroke="{A}" stroke-opacity="0.6" stroke-width="2"/>
  <polygon points="362,402 306,310 272,352 282,430" fill="#1c1728" stroke="{A}" stroke-opacity="0.6" stroke-width="2"/>
  <g transform="translate(330 448)">
    <path d="M20 0 L38 6 V22 C38 34 30 42 20 46 C10 42 2 34 2 22 V6 Z" fill="#0b0712" stroke="{A}" stroke-width="3"/>
    <path d="M11 22 L18 29 L30 16" fill="none" stroke="{A}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
  </g>

  <!-- back hair -->
  <polygon points="{poly(back)}" fill="url(#hair)" stroke="#07050c" stroke-width="3" stroke-linejoin="round"/>
  <polygon points="{poly(side_left)}" fill="url(#hair)" stroke="#07050c" stroke-width="2.5" stroke-linejoin="round"/>
  <polygon points="{poly(side_right)}" fill="url(#hair)" stroke="#07050c" stroke-width="2.5" stroke-linejoin="round"/>

  <!-- neck -->
  <path d="M230 318 L228 372 C246 382 266 382 284 372 L282 318 Z" fill="#d39f84"/>
  <path d="M230 326 C246 346 266 346 282 326 L282 344 C266 358 246 358 230 344 Z" fill="#a8735c" opacity="0.6"/>

  <!-- face: sharp jaw -->
  <path d="M186 178 C186 246 198 296 236 338 L256 350 L276 338 C314 296 326 246 326 178 Z" fill="url(#skin)" stroke="#5a3226" stroke-width="2"/>
  <path d="M188 236 C182 226 172 232 176 248 C178 262 186 268 192 266 Z" fill="#e3b79c" stroke="#5a3226" stroke-width="1.5"/>
  <path d="M324 236 C330 226 340 232 336 248 C334 262 326 268 320 266 Z" fill="#e3b79c" stroke="#5a3226" stroke-width="1.5"/>
  <!-- intensity shading -->
  <path d="M188 180 L324 180 L322 230 C290 214 222 214 190 230 Z" fill="#5a2f3f" opacity="0.32"/>
  <path d="M206 300 C220 326 236 340 256 348 C238 330 226 316 220 298 Z" fill="#a8735c" opacity="0.35"/>

  <!-- brows: heavy, angled into a V -->
  <polygon points="194,222 252,244 248,252 192,232" fill="#120c1f"/>
  <polygon points="318,222 260,244 264,252 320,232" fill="#120c1f"/>

  <!-- eyes -->
  <path d="M196 240 L250 256 L246 266 C232 274 212 272 202 262 Z" fill="#fff6fb"/>
  <path d="M316 240 L262 256 L266 266 C280 274 300 272 310 262 Z" fill="#fff6fb"/>
  <g clip-path="url(#eyeL)">
    <circle cx="226" cy="259" r="12.5" fill="url(#iris)"/>
    <ellipse cx="226" cy="259" rx="2.6" ry="9" fill="#12030c"/>
    <circle cx="221" cy="254" r="3" fill="#fff"/>
  </g>
  <g clip-path="url(#eyeR)">
    <circle cx="286" cy="259" r="12.5" fill="url(#iris)"/>
    <ellipse cx="286" cy="259" rx="2.6" ry="9" fill="#12030c"/>
    <circle cx="281" cy="254" r="3" fill="#fff"/>
  </g>
  <circle cx="226" cy="259" r="14" fill="{A}" opacity="0.35" filter="url(#soft)"/>
  <circle cx="286" cy="259" r="14" fill="{A}" opacity="0.35" filter="url(#soft)"/>
  <path d="M190 236 L252 256" stroke="#07050c" stroke-width="6" stroke-linecap="round"/>
  <path d="M322 236 L260 256" stroke="#07050c" stroke-width="6" stroke-linecap="round"/>
  <path d="M190 236 L180 228" stroke="#07050c" stroke-width="4" stroke-linecap="round"/>
  <path d="M322 236 L332 228" stroke="#07050c" stroke-width="4" stroke-linecap="round"/>
  <path d="M206 268 C220 276 236 274 246 266" fill="none" stroke="#5a3226" stroke-width="1.8"/>
  <path d="M306 268 C292 276 276 274 266 266" fill="none" stroke="#5a3226" stroke-width="1.8"/>
  <!-- under-eye intensity lines -->
  <path d="M210 280 L222 278 M214 286 L224 284" stroke="#a8735c" stroke-width="1.6" stroke-linecap="round"/>

  <!-- scar across the right eye -->
  <path d="M302 222 L290 296" stroke="#c97c7c" stroke-width="3.5" stroke-linecap="round"/>
  <path d="M291 236 L303 240 M289 284 L299 288" stroke="#c97c7c" stroke-width="2" stroke-linecap="round"/>

  <!-- nose -->
  <path d="M258 270 L250 294 L262 294" fill="none" stroke="#9a6550" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>
  <!-- smirk with a fang -->
  <path d="M232 314 C246 322 266 320 284 306" fill="none" stroke="#4a2018" stroke-width="3.2" stroke-linecap="round"/>
  <path d="M264 318 L268 328 L272 316 Z" fill="#ffffff" stroke="#4a2018" stroke-width="1"/>
  <path d="M284 306 L290 302" stroke="#4a2018" stroke-width="2.4" stroke-linecap="round"/>

  <!-- hair cap + front bangs -->
  <g fill="url(#hair)" stroke="#07050c" stroke-width="3" stroke-linejoin="round">
    <path d="{cap}"/>
    {bangs_svg}
  </g>
  <!-- glossy strand highlights -->
  <g fill="none" stroke="{T['hair_hi']}" stroke-linecap="round" stroke-opacity="0.6">
    <path d="M206 126 Q230 110 254 112" stroke-width="4"/>
    <path d="M270 112 Q296 114 314 130" stroke-width="3"/>
    <path d="M190 168 Q186 200 180 232" stroke-width="2.5"/>
    <path d="M318 170 Q326 204 334 236" stroke-width="2.5"/>
    <path d="M232 158 Q236 180 238 204" stroke-width="2"/>
  </g>
  <path d="M146 120 L120 64 M368 116 L398 66 M256 66 L256 20" stroke="{A}" stroke-opacity="0.55" stroke-width="2.5" stroke-linecap="round"/>
</g>
<circle cx="256" cy="256" r="253" fill="none" stroke="{A}" stroke-opacity="0.6" stroke-width="5"/>
</svg>
"""
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT)
