"""Shared look for the profile SVGs, taken from vitorbizarra.github.io.

Neo-brutalist bento: 2px borders, hard offset shadow, monochrome #0496ff.
Every asset is written twice, profile/<name>-light.svg and -dark.svg, and the
README picks one with <picture> and prefers-color-scheme.
"""
import os
from html import escape

OUT = os.path.dirname(os.path.abspath(__file__))

MONO = "'JetBrains Mono',ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
DISPLAY = "'Space Mono'," + MONO
CW = 0.6  # width of one monospace character, in em

SHADOW = 6  # offset of the hard shadow; every SVG reserves it on the right and bottom
RADIUS = 12

THEMES = {
    "light": {
        "bg": "#eef7ff",
        "surface": "#ffffff",
        "surface2": "#dbefff",
        "ink": "#001b33",
        "muted": "#3a6386",
        "accent": "#0496ff",
        "accent_ink": "#001b33",
        "line": "#001b33",
        "shadow": "#001b33",
        "paper": "#ffffff",
        "mid": "#7cc6ff",
        "levels": ["#dbefff", "#9fd3ff", "#4fb2ff", "#0496ff", "#00579c"],
    },
    "dark": {
        "bg": "#000e1c",
        "surface": "#031a2f",
        "surface2": "#062a4a",
        "ink": "#d9efff",
        "muted": "#7fb3dc",
        "accent": "#0496ff",
        "accent_ink": "#000e1c",
        "line": "#d9efff",
        "shadow": "#0496ff",
        "paper": "#d9efff",
        "mid": "#0a5fa6",
        "levels": ["#062a4a", "#0a4a80", "#0670c4", "#0496ff", "#8fd0ff"],
    },
}

# The terminal is dark in both themes, as on the site.
TERM = {"bg": "#001b33", "text": "#d9efff", "prompt": "#0496ff"}


def esc(value):
    return escape(str(value), quote=True)


def fmt(n):
    """Format a number for the page, without trailing zeros."""
    return f"{n:.2f}".rstrip("0").rstrip(".")


def text_width(s, size):
    return len(s) * size * CW


def wrap(s, size, width):
    """Split text into lines that fit width, assuming a monospace font."""
    limit = max(1, int(width // (size * CW)))
    lines, current = [], ""
    for word in s.split():
        candidate = f"{current} {word}".strip()
        if len(candidate) <= limit:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def text(x, y, s, size, fill, weight=400, anchor="start", family=MONO, spacing=None,
         cls=None, length=None, style=None):
    attrs = [
        f'x="{fmt(x)}"', f'y="{fmt(y)}"', f'font-family="{family}"', f'font-size="{fmt(size)}"',
        f'font-weight="{weight}"', f'fill="{fill}"',
    ]
    if anchor != "start":
        attrs.append(f'text-anchor="{anchor}"')
    if spacing is not None:
        attrs.append(f'letter-spacing="{fmt(spacing)}"')
    if length is not None:
        attrs.append(f'textLength="{fmt(length)}" lengthAdjust="spacingAndGlyphs"')
    if cls:
        attrs.append(f'class="{cls}"')
    if style:
        attrs.append(f'style="{style}"')
    return f'<text {" ".join(attrs)} xml:space="preserve">{esc(s)}</text>'


def mono(x, y, s, size, fill, weight=400, cls=None, style=None):
    """Monospace text forced to its nominal width, so columns line up in any font."""
    return text(x, y, s, size, fill, weight, length=text_width(s, size), cls=cls, style=style)


def tag(x, y, label, t, icon_name=None, color=None):
    """The small uppercase label at the top of every tile."""
    color = color or t["muted"]
    parts = []
    if icon_name:
        parts.append(icon(icon_name, x, y - 11, 13, color))
        x += 20
    parts.append(text(x, y, label.upper(), 11, color, weight=700, spacing=0.9))
    return "".join(parts)


def tile(x, y, w, h, t, fill=None, shadow=True, r=RADIUS):
    """A bento tile: the box spans w x h, its shadow falls SHADOW px beyond it."""
    parts = []
    if shadow:
        parts.append(f'<rect x="{fmt(x + SHADOW + 1)}" y="{fmt(y + SHADOW + 1)}" width="{fmt(w - 2)}" '
                     f'height="{fmt(h - 2)}" rx="{r}" fill="{t["shadow"]}"/>')
    parts.append(f'<rect x="{fmt(x + 1)}" y="{fmt(y + 1)}" width="{fmt(w - 2)}" height="{fmt(h - 2)}" '
                 f'rx="{r}" fill="{fill or t["surface"]}" stroke="{t["line"]}" stroke-width="2"/>')
    return "".join(parts)


def clip(cid, x, y, w, h, r=RADIUS):
    return (f'<clipPath id="{cid}"><rect x="{fmt(x + 1)}" y="{fmt(y + 1)}" width="{fmt(w - 2)}" '
            f'height="{fmt(h - 2)}" rx="{r}"/></clipPath>')


def chip(x, y, label, t, size=11, fill="none", color=None, stroke=None):
    """A pill with a border. Returns (markup, width)."""
    pad = size * 0.8
    w = text_width(label, size) + pad * 2
    h = size * 1.9
    color = color or t["ink"]
    markup = (f'<rect x="{fmt(x + 1)}" y="{fmt(y + 1)}" width="{fmt(w - 2)}" height="{fmt(h - 2)}" '
              f'rx="{fmt(h / 2)}" fill="{fill}" stroke="{stroke or t["line"]}" stroke-width="2"/>'
              + text(x + pad, y + h / 2 + size * 0.36, label, size, color, weight=700,
                     length=text_width(label, size)))
    return markup, w


def chips(x, y, labels, t, max_x, size=11, gap=6, row_gap=8, cls=None):
    """Lay chips out left to right, wrapping at max_x. Returns (markup, bottom)."""
    parts, cx, cy = [], x, y
    h = size * 1.9
    for i, label in enumerate(labels):
        w = text_width(label, size) + size * 1.6
        if cx + w > max_x and cx > x:
            cx, cy = x, cy + h + row_gap
        markup, w = chip(cx, cy, label, t, size)
        if cls:
            markup = f'<g class="{cls}" style="animation-delay:{i * 0.09:.2f}s">{markup}</g>'
        parts.append(markup)
        cx += w + gap
    return "".join(parts), cy + h


def motion(rules, keyframes=""):
    """Animations only run for visitors who did not ask for reduced motion."""
    return (f"<style>@media (prefers-reduced-motion: no-preference) {{{rules}}}\n{keyframes}</style>")


# Icons from the site's sprite: 24x24, stroked unless marked filled.
ICONS = {
    "github": (True, '<path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>'),
    "linkedin": (True, '<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 1 1 0-4.125 2.062 2.062 0 0 1 0 4.125zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>'),
    "mail": (False, '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>'),
    "arrow-up-right": (False, '<path d="M7 17 17 7M7 7h10v10"/>'),
    "globe": (False, '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>'),
    "package": (False, '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16zM3.3 7 12 12l8.7-5M12 22V12"/>'),
    "pin": (False, '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>'),
    "user": (False, '<circle cx="12" cy="8" r="4"/><path d="M20 21a8 8 0 0 0-16 0"/>'),
    "signal": (False, '<path d="M2 12h3l3-8 4 16 3-8h7"/>'),
    "layers": (False, '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>'),
    "server": (False, '<rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/><path d="M6 6h.01M6 18h.01"/>'),
    "layout": (False, '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>'),
    "database": (False, '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5M3 12a9 3 0 0 0 18 0"/>'),
    "shield": (False, '<path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>'),
    "sparkles": (False, '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 3v4M17 5h4M5 17v4M3 19h4"/>'),
    "monitor": (False, '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>'),
    "briefcase": (False, '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>'),
    "cap": (False, '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>'),
    "zap": (False, '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>'),
    "code": (False, '<path d="m16 18 6-6-6-6M8 6l-6 6 6 6"/>'),
    "cube": (False, '<path d="M21 16V8l-9-5-9 5v8l9 5 9-5z"/><path d="M3.3 7.5 12 12l8.7-4.5M12 22V12"/>'),
    "calendar": (False, '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>'),
}


def icon(name, x, y, size, color, stroke_width=2.2):
    filled, paths = ICONS[name]
    paint = (f'fill="{color}" stroke="none"' if filled else
             f'fill="none" stroke="{color}" stroke-width="{stroke_width}" stroke-linecap="round" stroke-linejoin="round"')
    return f'<g transform="translate({fmt(x)} {fmt(y)}) scale({fmt(size / 24)})" {paint}>{paths}</g>'


def save(name, width, height, title, draw):
    """Write name-light.svg and name-dark.svg. draw(t) returns the inner markup."""
    for theme, t in THEMES.items():
        body = draw(t)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(width)} {fmt(height)}" '
               f'width="{fmt(width)}" height="{fmt(height)}" role="img">\n'
               f'<title>{esc(title)}</title>\n{body}\n</svg>\n')
        path = os.path.join(OUT, f"{name}-{theme}.svg")
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(svg)
