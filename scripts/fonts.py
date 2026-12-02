"""Embed the bundled woff2 font subsets into SVGs as data URIs.

SVGs shown through <img> (as GitHub does) cannot load external fonts, so each card carries its own.
"""
import base64
import os

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")

FACES = {
    "playfair-700": ("Playfair Display", 700, "normal"),
    "playfair-700i": ("Playfair Display", 700, "italic"),
    "inter-400": ("Inter", 400, "normal"),
    "inter-600": ("Inter", 600, "normal"),
    "inter-700": ("Inter", 700, "normal"),
    "jbmono-500": ("JetBrains Mono", 500, "normal"),
    "jbmono-700": ("JetBrains Mono", 700, "normal"),
}

SERIF = "'Playfair Display',Georgia,'Times New Roman',serif"
SANS = "'Inter','Segoe UI',Arial,sans-serif"
MONO = "'JetBrains Mono',Consolas,'Courier New',monospace"


def font_css(*keys):
    rules = []
    for key in keys:
        family, weight, style = FACES[key]
        with open(os.path.join(DIR, f"{key}.woff2"), "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        rules.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    return "\n".join(rules)
