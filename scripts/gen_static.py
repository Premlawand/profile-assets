"""Static pink-theme cards for the profile README: about, certifications, projects.

Usage: python scripts/gen_static.py <avatar-256.png> <out_dir>
"""
import base64
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import MONO, SANS, SERIF, font_css  # noqa: E402

AVATAR, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

BG, PANEL, BORDER = "#0d0816", "#160d24", "#3b2550"
PINK, PURPLE, CYAN, TEXT, MUTED = "#ff79c6", "#bd93f9", "#7df9ff", "#f2e9ff", "#a99bc2"

FONT_CSS = font_css("playfair-700", "playfair-700i", "inter-400", "inter-600", "inter-700", "jbmono-500")
STYLE = f"""<style>
  {FONT_CSS}
  .s {{ font-family: {SANS}; }} .m {{ font-family: {MONO}; font-weight: 500; }}
  .serif {{ font-family: {SERIF}; font-weight: 700; }} .it {{ font-style: italic; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(8px) }} to {{ opacity: 1; transform: none }} }}
  .r {{ animation: rise .6s ease both; }}
</style>"""

DEFS = f"""<defs>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{PINK}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{PANEL}"/><stop offset="1" stop-color="{BG}"/>
  </linearGradient>
  <linearGradient id="title" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffe680"/><stop offset="0.5" stop-color="{PINK}"/><stop offset="1" stop-color="{PURPLE}"/>
  </linearGradient>
</defs>"""


def card(w, h, body, label):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
{STYLE}
{DEFS}
<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="16" fill="url(#fill)" stroke="url(#edge)" stroke-width="2"/>
{body}
</svg>
"""


def chip(x, y, text, color):
    w = 14 + len(text) * 7.4
    return (f'<g transform="translate({x:.0f} {y:.0f})"><rect width="{w:.0f}" height="24" rx="12" fill="{color}" fill-opacity="0.14" '
            f'stroke="{color}" stroke-opacity="0.6"/><text x="{w / 2:.0f}" y="16.5" text-anchor="middle" class="m" font-size="12" '
            f'fill="{color}">{escape(text)}</text></g>', w)


def shield(x, y, s=1.0, color=PINK):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M20 0 L38 6 V22 C38 34 30 42 20 46 C10 42 2 34 2 22 V6 Z" '
            f'fill="{color}" fill-opacity="0.12" stroke="{color}" stroke-width="2.5"/><path d="M11 22 L18 29 L30 16" fill="none" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')


# ---------------------------------------------------------------- about ----
avatar = base64.b64encode(open(AVATAR, "rb").read()).decode()
about_lines = [
    ("Cybersecurity Trainee", "SOC, network defense & threat detection"),
    ("Training", "SOC track @ NMD Pvt. Ltd., Pune"),
    ("Toolkit", "Wireshark · Nmap · Splunk · Packet Tracer"),
    ("Next goal", "threat hunting & detection engineering"),
    ("Status", "open to SOC Analyst L1 roles"),
]
W, H = 860, 330
parts = [
    f'<text x="40" y="58" class="m" font-size="14" fill="{MUTED}">~/about-me</text>',
    f'<text x="40" y="96" class="serif it" font-size="36" fill="url(#title)">Defender in training.</text>',
]
for i, (k, v) in enumerate(about_lines):
    y = 140 + i * 36
    parts.append(
        f'<g class="r" style="animation-delay:{0.15 * i:.2f}s">'
        f'<path d="M42 {y - 9} l8 5 l-8 5 z" fill="{PINK}"/>'
        f'<text x="60" y="{y}" class="s" font-size="16" font-weight="400"><tspan fill="{TEXT}" font-weight="600">{escape(k)}</tspan>'
        f'<tspan fill="{MUTED}">  {escape(v)}</tspan></text></g>'
    )
parts.append(
    f'<defs><clipPath id="av"><circle cx="{W - 140}" cy="{H / 2}" r="104"/></clipPath></defs>'
    f'<circle cx="{W - 140}" cy="{H / 2}" r="112" fill="none" stroke="url(#edge)" stroke-width="4"/>'
    f'<image x="{W - 244}" y="{H / 2 - 104}" width="208" height="208" clip-path="url(#av)" href="data:image/png;base64,{avatar}"/>'
)
open(os.path.join(OUT, "about-pink.svg"), "w", encoding="utf-8").write(card(W, H, "\n".join(parts), "About me"))

# --------------------------------------------------------- certifications ----
certs = [
    ("Ethical Hacker", "Cisco Networking Academy", "2026", PINK),
    ("Introduction to Cybersecurity", "Cisco Networking Academy", "2026", PURPLE),
    ("Generative AI for Cyber Security", "Udemy", "2026", CYAN),
    ("Cybersecurity Training", "NMD Pvt. Ltd.", "IN PROGRESS", "#ffb86c"),
]
W, H = 860, 250
parts = [f'<text x="32" y="44" class="m" font-size="14" fill="{MUTED}">~/certs</text>']
cw, ch = (W - 32 * 2 - 20) / 2, 80
for i, (title, issuer, when, color) in enumerate(certs):
    x = 32 + (i % 2) * (cw + 20)
    y = 64 + (i // 2) * (ch + 18)
    t = title if len(title) <= 34 else title[:32] + "…"
    c, cwid = chip(0, 0, when, color)
    parts.append(
        f'<g class="r" style="animation-delay:{0.12 * i:.2f}s">'
        f'<rect x="{x:.0f}" y="{y}" width="{cw:.0f}" height="{ch}" rx="12" fill="{BG}" stroke="{color}" stroke-opacity="0.45"/>'
        f'{shield(x + 16, y + 17, 0.95, color)}'
        f'<text x="{x + 70:.0f}" y="{y + 34}" class="serif" font-size="17" fill="{TEXT}">{escape(t)}</text>'
        f'<text x="{x + 70:.0f}" y="{y + 58}" class="s" font-size="13" fill="{MUTED}">{escape(issuer)}</text>'
        f'<g transform="translate({x + cw - cwid - 14:.0f} {y + 42})">{c}</g></g>'
    )
open(os.path.join(OUT, "certs-pink.svg"), "w", encoding="utf-8").write(card(W, H, "\n".join(parts), "Certifications"))

# --------------------------------------------------------------- projects ----
projects = [
    ("soc-lab", "SOC Monitoring & Threat Detection Lab", "Blue Team · SOC",
     ["Triage alerts end to end in a SIEM lab,", "pull IOCs and escalate with clean tickets."],
     ["SIEM", "Splunk", "IOC", "IR"], PINK),
    ("net-lab", "Network Threat Investigation Lab", "Network Forensics",
     ["Dissect PCAPs in Wireshark and flag", "anomalous DNS, HTTP and port activity."],
     ["Wireshark", "TCP/IP", "DNS", "PCAP"], PURPLE),
    ("resortnet", "ResortNet Hotel Network Design", "Network Architecture",
     ["Multi-floor hotel network with VLAN", "segmentation, routing and wireless APs."],
     ["Packet Tracer", "VLAN", "Routing"], CYAN),
    ("portfolio", "Cybersecurity Portfolio", "Web · Cloudflare Workers",
     ["SOC-style portfolio with a printable", "resume, SEO and Lighthouse 100s."],
     ["Next.js", "TypeScript", "Tailwind"], "#ffb86c"),
]
# open-source security tools (github.com/Premlawand/<repo>)
ORANGE = "#ffb86c"
tools = [
    ("log-sentinel", "Detection · Linux", ["SSH brute force, password spraying and", "logins after attack in auth.log."], ["Python", "SOC", "T1110"], PINK),
    ("phish-inspector", "Email Security", ["Scores reported .eml phish: SPF/DKIM,", "spoofing, look-alike links, attachments."], ["Python", "Phishing", "T1566"], PURPLE),
    ("ioc-extractor", "Threat Intel", ["Pulls IPs, domains, hashes and CVEs out", "of reports; refang + defang built in."], ["Python", "CTI", "IOC"], CYAN),
    ("pcap-hunter", "Network Forensics", ["Pcap parser from scratch: port scans,", "DNS tunneling, beaconing, clear creds."], ["Python", "PCAP", "T1071"], ORANGE),
    ("win-event-triage", "Detection · Windows", ["ATT&CK-mapped rules for Windows events:", "spray, Mimikatz, new admins, log wipes."], ["Python", "SIEM", "Sysmon"], PINK),
    ("fw-rule-auditor", "Network Defense", ["Audits iptables and Cisco ACLs: any/any,", "exposed RDP/SMB, shadowed rules."], ["Python", "Firewall", "ACL"], PURPLE),
    ("vlsm-planner", "Networking", ["VLSM plan plus ready-to-paste Cisco", "sub-interface, VLAN and DHCP config."], ["Python", "Cisco", "CCNA"], CYAN),
    ("tls-cert-watch", "DevSecOps", ["Cert expiry, trust, hostname, TLS 1.0", "and weak ciphers, with CI exit codes."], ["Python", "TLS", "CI"], ORANGE),
    ("sec-headers-check", "AppSec", ["Grades HTTP security headers A+ to F:", "HSTS, CSP, cookies, CORS, leaks."], ["Python", "OWASP", "CSP"], PINK),
    ("incident-report-kit", "Incident Response", ["Incident JSON to a polished report:", "timeline, MTTD, ATT&CK, NIST playbook."], ["Python", "DFIR", "NIST"], PURPLE),
]
projects += [(f"tool-{name}", name, tag, desc, tech, color) for name, tag, desc, tech, color in tools]

for slug, title, tag, desc, tech, color in projects:
    W, H = 420, 210
    parts = [
        f'<rect x="12" y="22" width="4" height="{H - 44}" rx="2" fill="{color}"/>',
        f'<text x="28" y="40" class="m" font-size="12" fill="{color}">{escape(tag.upper())}</text>',
        f'<text x="28" y="70" class="serif" font-size="20" fill="{TEXT}">{escape(title)}</text>',
    ]
    for i, line in enumerate(desc):
        parts.append(f'<text x="28" y="{100 + i * 21}" class="s" font-size="14" fill="{MUTED}">{escape(line)}</text>')
    x = 28
    for t in tech:
        c, w = chip(x, 156, t, color)
        parts.append(c)
        x += w + 8
    open(os.path.join(OUT, f"project-{slug}.svg"), "w", encoding="utf-8").write(card(W, H, "\n".join(parts), title))

print("wrote cards to", OUT)
