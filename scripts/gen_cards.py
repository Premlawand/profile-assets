"""Generate terminal-style SVG cards for the GitHub profile README.

Outputs (into the directory given as argv[1], default "dist"):
  header.svg       terminal window header
  skill-radar.svg  security skill radar (from the portfolio skill levels)
  lang-radar.svg   language mix radar (from public repos)
  numbers.svg      "the numbers" stats card

Needs GITHUB_TOKEN in the environment for the GraphQL API. Standard library only.
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import MONO, SANS, SERIF, font_css  # noqa: E402

USER = "Premlawand"
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"

BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
GREEN = "#39d353"
GREEN_DIM = "#26a641"
TEXT = "#c9d1d9"
MUTED = "#8b949e"
FONT = MONO
FONT_CSS = font_css("jbmono-500", "jbmono-700", "inter-700", "playfair-700i")

# Average proficiency per category (scale 1-3) from the portfolio's data/skills.ts
SKILLS = [
    ("SOC / Blue Team", 2.38),
    ("Network Sec", 2.57),
    ("Linux/Systems", 2.17),
    ("Web/Email/Cloud", 1.86),
    ("Offensive", 2.14),
    ("Tooling", 2.33),
]

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests(states: MERGED) { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100, isFork: false) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}
"""


def gql():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        data = json.loads(r.read())
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def frame(w, h, title, body):
    """A dark terminal window with traffic-light dots and a title."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<style>
  {FONT_CSS}
  text {{ font-family: {FONT}; font-weight: 500; }}
  .n {{ font-family: {SANS}; font-weight: 700; }} .serif {{ font-family: {SERIF}; font-style: italic; font-weight: 700; }}
  .t {{ fill: {TEXT}; }} .m {{ fill: {MUTED}; }} .g {{ fill: {GREEN}; }}
  @keyframes fade {{ from {{ opacity: 0 }} to {{ opacity: 1 }} }}
  @keyframes blink {{ 50% {{ opacity: 0 }} }}
  @keyframes grow {{ from {{ transform: scale(0) }} to {{ transform: scale(1) }} }}
</style>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<rect x="0.5" y="0.5" width="{w - 1}" height="30" rx="10" fill="{PANEL}"/>
<rect x="0.5" y="20" width="{w - 1}" height="11" fill="{PANEL}"/>
<line x1="0" y1="31" x2="{w}" y2="31" stroke="{BORDER}"/>
<circle cx="18" cy="16" r="5.5" fill="#ff5f56"/><circle cx="36" cy="16" r="5.5" fill="#ffbd2e"/><circle cx="54" cy="16" r="5.5" fill="#27c93f"/>
<text x="{w / 2}" y="20" text-anchor="middle" class="m" font-size="12">{escape(title)}</text>
{body}
</svg>
"""


def header():
    lines = [
        ("$ whoami", MUTED, 14, 0.2),
        ("Prem Lawand", GREEN, 34, 0.7),
        ("$ cat role.txt", MUTED, 14, 1.3),
        ("Cybersecurity Trainee | SOC Analyst L1", TEXT, 17, 1.8),
        ("$ ./status --check", MUTED, 14, 2.4),
        ("[ OK ] Open to SOC Analyst L1 / Cybersecurity Analyst roles", GREEN_DIM, 14, 2.9),
    ]
    y, parts = 62, []
    for txt, color, size, delay in lines:
        y += size + 12
        parts.append(
            f'<text x="28" y="{y}" fill="{color}" font-size="{size}" font-weight="{700 if size > 30 else 400}" '
            f'style="animation:fade .4s ease {delay}s backwards">{escape(txt)}</text>'
        )
    parts.append(
        f'<rect x="28" y="{y + 14}" width="10" height="18" fill="{GREEN}" '
        f'style="animation:fade .1s linear 3.4s backwards, blink 1s step-end 3.5s infinite"/>'
    )
    # small shield glyph on the right
    parts.append(
        f'<g transform="translate(700 70)" opacity="0.9"><path d="M60 0 L110 18 V62 C110 96 88 120 60 132 C32 120 10 96 10 62 V18 Z" '
        f'fill="none" stroke="{GREEN}" stroke-width="3"/><path d="M38 66 L54 82 L84 50" fill="none" stroke="{GREEN}" stroke-width="5" '
        f'stroke-linecap="round" stroke-linejoin="round"/></g>'
    )
    return frame(860, 270, "prem@soc: ~", "\n".join(parts))


def radar(title, axes, max_value, fmt):
    """axes: list of (label, value). Draws a hexagon-style radar chart."""
    w, h = 420, 340
    cx, cy, r = w / 2, 190, 96
    n = len(axes)
    ang = [-math.pi / 2 + 2 * math.pi * i / n for i in range(n)]
    pt = lambda a, k: (cx + math.cos(a) * r * k, cy + math.sin(a) * r * k)
    parts = []
    for k in (0.25, 0.5, 0.75, 1.0):
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(a, k) for a in ang))
        parts.append(f'<polygon points="{poly}" fill="none" stroke="{BORDER}" stroke-width="1"/>')
    for a in ang:
        x, y = pt(a, 1)
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{BORDER}"/>')
    vals = " ".join(
        f"{x:.1f},{y:.1f}" for x, y in (pt(a, max(v / max_value, 0.04)) for a, (_, v) in zip(ang, axes))
    )
    parts.append(
        f'<g style="transform-origin:{cx}px {cy}px;animation:grow .9s ease-out both">'
        f'<polygon points="{vals}" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="2"/>'
    )
    for a, (_, v) in zip(ang, axes):
        x, y = pt(a, max(v / max_value, 0.04))
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{GREEN}"/>')
    parts.append("</g>")
    for a, (label, v) in zip(ang, axes):
        x, y = pt(a, 1.2)
        anchor = "middle" if abs(math.cos(a)) < 0.3 else ("start" if math.cos(a) > 0 else "end")
        parts.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="t" font-size="11.5">{escape(label)}</text>')
        parts.append(f'<text x="{x:.1f}" y="{y + 14:.1f}" text-anchor="{anchor}" class="g" font-size="10.5">{fmt(v)}</text>')
    return frame(w, h, title, "\n".join(parts))


def numbers(u):
    days = [d for wk in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in wk["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    total = u["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    best = max((d["contributionCount"] for d in days), default=0)
    active = sum(1 for d in days if d["contributionCount"] > 0)
    # current streak (today may still be empty, so allow starting from yesterday)
    streak, i = 0, len(days) - 1
    if i >= 0 and days[i]["contributionCount"] == 0:
        i -= 1
    while i >= 0 and days[i]["contributionCount"] > 0:
        streak, i = streak + 1, i - 1
    longest = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, cur)
    repos = u["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    stats = [
        (f"{total:,}", "contributions (1y)"),
        (str(best), "highest in a day"),
        (f"{streak}d", "current streak"),
        (f"{longest}d", "longest streak"),
        (str(active), "active days (1y)"),
        (str(u["pullRequests"]["totalCount"]), "merged PRs"),
        (str(repos["totalCount"]), "public repos"),
        (str(stars), "total stars"),
    ]
    w, h = 860, 230
    parts = [f'<text x="28" y="60" class="g" font-size="14">{USER.lower()}</text>',
             f'<text x="{w - 28}" y="60" text-anchor="end" class="m" font-size="12">at a glance · updated {dt.date.today():%d %b %Y}</text>']
    col_w = (w - 56) / 4
    for idx, (val, label) in enumerate(stats):
        col, row = idx % 4, idx // 4
        x, y = 28 + col * col_w, 110 + row * 70
        delay = 0.1 * idx
        parts.append(f'<g style="animation:fade .5s ease {delay:.1f}s backwards">'
                     f'<text x="{x}" y="{y}" class="t n" font-size="28">{escape(val)}</text>'
                     f'<text x="{x}" y="{y + 20}" class="m" font-size="12">{escape(label)}</text></g>')
    return frame(w, h, "~/ the numbers", "\n".join(parts))


THEMES = {
    "": dict(BG="#0d1117", PANEL="#161b22", BORDER="#30363d", GREEN="#39d353", GREEN_DIM="#26a641"),
    "-pink": dict(BG="#0d0816", PANEL="#1a1026", BORDER="#3b2550", GREEN="#ff79c6", GREEN_DIM="#bd93f9"),
}


def set_theme(name):
    globals().update(THEMES[name])


def main():
    os.makedirs(OUT, exist_ok=True)
    u = gql()
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    tot = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    lang_axes = [(name, 100 * size / tot) for name, size in top]
    while len(lang_axes) < 3:  # a radar needs at least 3 axes
        lang_axes.append(("—", 0))
    peak = max(v for _, v in lang_axes) or 1

    set_theme("")
    files = {"header.svg": header()}
    for suffix in THEMES:
        set_theme(suffix)
        files.update(themed(suffix, lang_axes, peak, u))
    for name, svg in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print("wrote", name)


def themed(suffix, lang_axes, peak, u):
    return {
        f"skill-radar{suffix}.svg": radar(f"{USER.lower()} · skill radar", SKILLS, 3, lambda v: f"{100 * v / 3:.0f}%"),
        f"lang-radar{suffix}.svg": radar(f"{USER.lower()} · language mix", lang_axes, peak, lambda v: f"{v:.1f}%"),
        f"numbers{suffix}.svg": numbers(u),
        f"activity{suffix}.svg": activity(u),
    }


def activity(u, n_days=31):
    """Area line chart of daily contributions over the last n_days."""
    days = sorted(
        (d for wk in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in wk["contributionDays"]),
        key=lambda d: d["date"],
    )[-n_days:]
    w, h = 860, 330
    left, right, top, bottom = 56, 24, 78, 62
    pw, ph = w - left - right, h - top - bottom
    peak = max([d["contributionCount"] for d in days] + [1])
    step = max(1, math.ceil(peak / 5))
    ymax = step * 5
    xs = [left + pw * i / max(1, len(days) - 1) for i in range(len(days))]
    ys = [top + ph * (1 - d["contributionCount"] / ymax) for d in days]

    # smooth path (Catmull-Rom -> cubic Bezier)
    pts = list(zip(xs, ys))
    path = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(top + ph, p1[1] + (p2[1] - p0[1]) / 6))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(top + ph, p2[1] - (p3[1] - p1[1]) / 6))
        path += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    area = path + f" L{xs[-1]:.1f},{top + ph} L{xs[0]:.1f},{top + ph} Z"

    parts = [
        f'<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{GREEN_DIM}" stop-opacity="0.55"/><stop offset="1" stop-color="{GREEN_DIM}" stop-opacity="0.02"/>'
        f"</linearGradient></defs>",
        f'<text x="{w / 2}" y="60" text-anchor="middle" class="g serif" font-size="19">{escape(USER[:4])}\'s contribution graph · last {len(days)} days</text>',
    ]
    for k in range(6):
        y = top + ph * k / 5
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + pw}" y2="{y:.1f}" stroke="{BORDER}" stroke-dasharray="3 4"/>')
        parts.append(f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" class="m" font-size="11">{ymax - step * k}</text>')
    for x, d in zip(xs, days):
        parts.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + ph}" stroke="{BORDER}" stroke-opacity="0.45"/>')
        parts.append(f'<text x="{x:.1f}" y="{top + ph + 18}" text-anchor="middle" class="m" font-size="10.5">{int(d["date"][-2:])}</text>')
    parts.append(f'<text x="{left + pw / 2}" y="{h - 14}" text-anchor="middle" class="m" font-size="11">days</text>')
    parts.append(f'<path d="{area}" fill="url(#area)"/>')
    parts.append(f'<path d="{path}" fill="none" stroke="{GREEN}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    for x, y in pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#ffffff" stroke="{GREEN}" stroke-width="2"/>')
    return frame(w, h, "~/ activity", "\n".join(parts))


if __name__ == "__main__":
    main()
