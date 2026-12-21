"""Generate the static profile assets (everything but the activity cards).

Usage: python profile/gen_assets.py
"""
import random

from theme import (CW, DISPLAY, MONO, SHADOW, TERM, chip, chips, clip, esc, fmt, icon, mono,
                   motion, save, tag, text, text_width, tile, wrap)

EASE = "cubic-bezier(0.2,0.8,0.2,1)"

# Cards are laid out for GitHub's README column: one wide (828), two (412) or three (273) per row.
WIDE, HALF, THIRD = 828, 412, 273
PROJECT_H = 304


# ---------------------------------------------------------------- banner

TERMINAL = [
    ("whoami", ["Vitor Bizarra · Fullstack Engineer"]),
    ("cat linguagens.txt", ["PHP  TypeScript  Python  Rust  C#"]),
    ("ls ~/projetos", ["perai-anota  tem-pe-aqui  tiny-deck", "laravel-gtag  rubiks-solver"]),
    ("echo $STATUS", ["Aberto a novas oportunidades"]),
]


def terminal(x, y, w, h, t):
    """The site's terminal tile, typing its commands in a loop."""
    size, lh = 12.5, 21
    cw = size * CW
    x0 = x + 18
    first_y = y + 66

    parts = [tile(x, y, w, h, t, fill=TERM["bg"]), clip("term", x, y, w, h)]
    parts.append(f'<g clip-path="url(#term)"><rect x="{x}" y="{y}" width="{w}" height="40" fill="{t["accent"]}"/></g>')
    parts.append(f'<line x1="{x}" y1="{y + 40}" x2="{x + w}" y2="{y + 40}" stroke="{t["line"]}" stroke-width="2"/>')
    for i in range(3):
        parts.append(f'<rect x="{x + 16 + i * 20}" y="{y + 14}" width="12" height="12" rx="3" '
                     f'fill="{t["surface"]}" stroke="{t["accent_ink"]}" stroke-width="2"/>')
    parts.append(text(x + w - 16, y + 25, "~/vitor — zsh", 12, t["accent_ink"], weight=700, anchor="end"))

    # Build the timeline: each command is typed, then its output appears.
    rules, keyframes, cursor_frames = [], [], []
    clock, row, idx = 0.5, 0, 0
    lines = []  # (kind, row, text, appear, typed_until)
    for command, outputs in TERMINAL:
        start = clock + 0.45
        end = start + len(command) * 0.075
        lines.append(("prompt", row, "$", clock, None))
        lines.append(("command", row, command, start, end))
        cursor_frames += [(clock, row, 0, "step-end"), (start, row, 0, f"steps({len(command)},end)"),
                          (end, row, len(command), "step-end")]
        row += 1
        appear = end + 0.35
        for output in outputs:
            lines.append(("output", row, output, appear, None))
            row += 1
        clock = appear + 0.75
    lines.append(("prompt", row, "$", clock, None))
    cursor_frames.append((clock, row, 0, "step-end"))
    final_row = row
    cycle = clock + 4.5

    def pct(seconds):
        return f"{seconds / cycle * 100:.3f}%"

    hidden, shown = "inset(-30% 100% -30% 0)", "inset(-30% 0 -30% 0)"
    for kind, row, s, appear, typed_until in lines:
        idx += 1
        cls = f"t{idx}"
        ly = first_y + row * lh
        if kind == "prompt":
            parts.append(mono(x0, ly, s, size, TERM["prompt"], weight=700, cls=cls))
        elif kind == "command":
            parts.append(mono(x0 + 2 * cw, ly, s, size, TERM["text"], weight=700, cls=cls))
        else:
            parts.append(mono(x0, ly, s, size, TERM["text"], cls=cls))
        if kind == "command":
            rules.append(f".{cls}{{animation:{cls} {cycle:.2f}s linear infinite}}")
            keyframes.append(
                f"@keyframes {cls}{{0%{{clip-path:{hidden}}}{pct(appear)}{{clip-path:{hidden};"
                f"animation-timing-function:steps({len(s)},end)}}{pct(typed_until)},97%{{clip-path:{shown}}}"
                f"97.01%,100%{{clip-path:{hidden}}}}}")
        else:
            rules.append(f".{cls}{{animation:{cls} {cycle:.2f}s step-end infinite}}")
            keyframes.append(f"@keyframes {cls}{{0%{{opacity:0}}{pct(appear)}{{opacity:1}}97%,100%{{opacity:0}}}}")

    # The cursor sits at the last prompt; the animation moves it relative to that spot.
    cx, cy = x0 + 2 * cw, first_y + final_row * lh
    parts.append(f'<rect class="cur" x="{fmt(cx)}" y="{fmt(cy - size * 0.86)}" width="{fmt(cw)}" '
                 f'height="{fmt(size * 1.12)}" fill="{TERM["prompt"]}"/>')
    frames = [(0, cursor_frames[0][1], 0, "step-end")] + cursor_frames
    steps = "".join(
        f"{pct(sec)}{{transform:translate({fmt(col * cw)}px,{fmt((r - final_row) * lh)}px);"
        f"animation-timing-function:{timing}}}" for sec, r, col, timing in frames)
    steps += f"100%{{transform:translate(0px,{fmt(-final_row * lh)}px)}}"
    rules.append(f".cur{{animation:cur {cycle:.2f}s linear infinite,blink 1.06s steps(1) infinite}}")
    keyframes.append(f"@keyframes cur{{{steps}}}@keyframes blink{{50%{{opacity:0}}}}")
    return "".join(parts), rules, keyframes


def banner():
    hero_w, term_x, h = 464, 480, 300

    def draw(t):
        parts = [tile(0, 0, hero_w, h, t)]
        parts.append(f'<g class="rise">{tag(28, 42, "fullstack engineer", t)}</g>')
        parts.append(f'<g class="rise r1">'
                     f'{text(26, 108, "Vitor", 62, t["ink"], weight=700, family=DISPLAY, spacing=-3)}'
                     f'{text(26, 168, "Bizarra", 62, t["ink"], weight=700, family=DISPLAY, spacing=-3)}</g>')
        lead = "Construo produtos de ponta a ponta — do banco de dados à interface, de sistemas legados a integrações com IA."
        lead_lines = "".join(text(28, 198 + i * 19, line, 13, t["muted"])
                             for i, line in enumerate(wrap(lead, 13, hero_w - 64)))
        parts.append(f'<g class="rise r2">{lead_lines}</g>')
        # Status, with the site's pulsing dot, and location.
        parts.append(f'<line x1="2" y1="250" x2="{hero_w - 2}" y2="250" stroke="{t["line"]}" stroke-width="2"/>')
        parts.append(f'<circle class="ring" cx="38" cy="274" r="6" fill="{t["accent"]}"/>'
                     f'<circle cx="38" cy="274" r="6" fill="{t["accent"]}"/>')
        parts.append(text(54, 278, "Aberto a novas oportunidades", 12, t["ink"], weight=700))
        place = "Sorocaba, SP"
        px = hero_w - 26 - text_width(place, 12)
        parts.append(icon("pin", px - 20, 265, 14, t["muted"]))
        parts.append(text(px, 278, place, 12, t["muted"], weight=700))

        term, rules, keyframes = terminal(term_x, 0, 822 - term_x, h, t)
        parts.append(term)
        rules += [
            f".rise{{animation:rise .9s {EASE} both}}.r1{{animation-delay:.08s}}.r2{{animation-delay:.16s}}",
            ".ring{animation:ring 2s ease-out infinite;transform-box:fill-box;transform-origin:center}",
        ]
        keyframes += ["@keyframes rise{from{opacity:0;transform:translateY(12px)}}",
                      "@keyframes ring{from{opacity:.7;transform:scale(1)}70%,to{opacity:0;transform:scale(2.4)}}"]
        parts.insert(0, motion("".join(rules), "".join(keyframes)))
        return "".join(parts)

    save("banner", WIDE, h + SHADOW,
         "Vitor Bizarra, Fullstack Engineer. Construo produtos de ponta a ponta, do banco de dados à interface, "
         "de sistemas legados a integrações com IA. Aberto a novas oportunidades. Sorocaba, SP.", draw)


# ---------------------------------------------------------------- links

LINKS = [
    ("site", "globe", "Portfólio", "vitorbizarra.github.io", True),
    ("linkedin", "linkedin", "LinkedIn", "in/vitor-bizarra", False),
    ("email", "mail", "E-mail", "vitorbizarracontato@gmail.com", False),
]


def links():
    w, h = THIRD - SHADOW, 64
    for slug, icon_name, label, sub, primary in LINKS:
        def draw(t, icon_name=icon_name, label=label, sub=sub, primary=primary):
            fill = t["accent"] if primary else t["surface"]
            ink = t["accent_ink"] if primary else t["ink"]
            muted = t["accent_ink"] if primary else t["muted"]
            sub_size = 10 if len(sub) > 24 else 11
            return "".join([
                tile(0, 0, w, h, t, fill=fill),
                icon(icon_name, 20, 21, 22, ink),
                text(56, 30, label, 16, ink, weight=700, family=DISPLAY),
                text(56, 48, sub, sub_size, muted, weight=500),
                icon("arrow-up-right", w - 36, 16, 18, ink, stroke_width=2.6),
            ])
        save(f"link-{slug}", THIRD, h + SHADOW, f"{label}: {sub}", draw)


# ---------------------------------------------------------------- section titles

SECTIONS = [
    ("about", "01", "Sobre"),
    ("impact", "02", "Impacto"),
    ("projects", "03", "Projetos"),
    ("experience", "04", "Experiência"),
    ("stack", "05", "Stack"),
    ("activity", "06", "Atividade"),
    ("contact", "07", "Contato"),
]


def sections():
    for slug, number, title in SECTIONS:
        def draw(t, number=number, title=title):
            x = 36
            end = x + text_width(title, 30) - len(title) * 1.2
            return "".join([
                motion(f".bar{{animation:bar 1s {EASE} .2s both;transform-box:fill-box;transform-origin:0 50%}}",
                       "@keyframes bar{from{transform:scaleX(0)}}"),
                text(0, 32, number, 13, t["accent"], weight=700),
                text(x, 34, title, 30, t["ink"], weight=700, family=DISPLAY, spacing=-1.2),
                f'<rect class="bar" x="{x}" y="42" width="{fmt(end - x)}" height="4" rx="2" fill="{t["accent"]}"/>',
            ])
        save(f"section-{slug}", 456, 50, f"{number} {title}", draw)


# ---------------------------------------------------------------- about

ABOUT = [
    ("status", "signal", "status", "Aberto a novas oportunidades", "Vagas e projetos como Fullstack Engineer"),
    ("experience", "code", "experiência", "4+ anos", "desenvolvendo software"),
    ("degree", "cap", "formação", "Tecnólogo em ADS", "FACENS · 2022 — 2024"),
    ("languages", "globe", "idiomas", "Português nativo", "Inglês C1"),
]


def about():
    w, h = HALF - SHADOW, 118
    for slug, icon_name, label, value, sub in ABOUT:
        def draw(t, slug=slug, icon_name=icon_name, label=label, value=value, sub=sub):
            parts = [tile(0, 0, w, h, t), tag(24, 36, label, t, icon_name)]
            vx = 24
            if slug == "status":
                parts.insert(0, motion(
                    ".ring{animation:ring 2s ease-out infinite;transform-box:fill-box;transform-origin:center}",
                    "@keyframes ring{from{opacity:.7;transform:scale(1)}70%,to{opacity:0;transform:scale(2.4)}}"))
                parts.append(f'<circle class="ring" cx="31" cy="68" r="6" fill="{t["accent"]}"/>'
                             f'<circle cx="31" cy="68" r="6" fill="{t["accent"]}"/>')
                vx = 46
            parts.append(text(vx, 74, value, 18, t["ink"], weight=700, family=DISPLAY, spacing=-0.4))
            parts.append(text(24, 98, sub, 13, t["muted"]))
            return "".join(parts)
        save(f"about-{slug}", HALF, h + SHADOW, f"{label.capitalize()}: {value}, {sub}", draw)


# ---------------------------------------------------------------- impact

RACES = [
    ("search", "velocidade", "9s", "250ms", 0.04, "Typesense + Scout em ~19 mil registros"),
    ("deploy", "deploy", "4h", "3min", 0.03, "FTP manual trocado por Git Hooks"),
]


def impact():
    w, h = THIRD - SHADOW, 180

    def legacy(t):
        ink = t["accent_ink"]
        lines = wrap("Sites legados migrados para PHP 8.3, com chamados de erro perto de zero", 12, w - 48)
        return "".join([
            tile(0, 0, w, h, t, fill=t["accent"]),
            tag(24, 34, "legado", t, "server", color=ink),
            text(22, 100, "50+", 52, ink, weight=700, family=DISPLAY, spacing=-2),
        ] + [text(24, 132 + i * 18, line, 12, ink, weight=500) for i, line in enumerate(lines)])

    save("impact-legacy", THIRD, h + SHADOW, "50+ sites legados migrados para PHP 8.3", legacy)

    for slug, label, before, after, share, note in RACES:
        def draw(t, label=label, before=before, after=after, share=share, note=note):
            parts = [
                motion(f".bar{{transform-box:fill-box;transform-origin:0 50%}}"
                       f".old{{animation:old 8s linear infinite}}.new{{animation:new 8s linear infinite}}",
                       "@keyframes old{0%,7.5%{transform:scaleX(0)}45%,92%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
                       "@keyframes new{0%,7.5%{transform:scaleX(0)}10.6%,92%{transform:scaleX(1)}100%{transform:scaleX(0)}}"),
                tile(0, 0, w, h, t),
                tag(24, 34, label, t, "zap"),
                f'<text x="22" y="74" font-family="{DISPLAY}" font-size="30" font-weight="700" fill="{t["ink"]}" '
                f'letter-spacing="-1.2">{esc(before)}<tspan fill="{t["accent"]}"> → </tspan>{esc(after)}</text>',
            ]
            track_x, track_w = 72, w - 72 - 64
            for i, (row_label, value, width, cls, color) in enumerate([
                ("Antes", before, 1.0, "old", t["muted"]),
                ("Depois", after, share, "new", t["accent"]),
            ]):
                ry = 94 + i * 22
                parts.append(text(24, ry + 11, row_label, 10.5, t["ink"], weight=700))
                parts.append(f'<rect x="{track_x + 1}" y="{ry + 1}" width="{track_w - 2}" height="14" rx="4" '
                             f'fill="{t["surface2"]}" stroke="{t["line"]}" stroke-width="2"/>')
                parts.append(f'<rect class="bar {cls}" x="{track_x + 3}" y="{ry + 3}" '
                             f'width="{fmt((track_w - 6) * width)}" height="10" rx="1.5" fill="{color}"/>')
                parts.append(text(w - 24, ry + 11, value, 10.5, t["ink"], weight=700, anchor="end"))
            for i, line in enumerate(wrap(note, 11.5, w - 48)):
                parts.append(text(24, 154 + i * 17, line, 11.5, t["muted"]))
            return "".join(parts)
        save(f"impact-{slug}", THIRD, h + SHADOW, f"{label.capitalize()}: de {before} para {after}. {note}", draw)


# ---------------------------------------------------------------- projects

def perai_art(t):
    ink, paper = t["accent_ink"], t["paper"]
    parts = [
        f'<rect x="200" y="18" width="184" height="96" rx="6" fill="{paper}" stroke="{ink}" stroke-width="2"/>',
        f'<line x1="200" y1="34" x2="384" y2="34" stroke="{ink}" stroke-width="2"/>',
        f'<line x1="246" y1="34" x2="246" y2="114" stroke="{ink}" stroke-width="2"/>',
    ]
    parts += [f'<rect x="{208 + i * 10}" y="23" width="6" height="6" rx="1.5" fill="{ink}"/>' for i in range(3)]
    for i, (width, fill) in enumerate([(30, ink), (24, t["accent"]), (28, ink), (20, ink)]):
        opacity = "" if fill != ink else ' opacity=".35"'
        parts.append(f'<rect x="{208 + (8 if i in (1, 2) else 0)}" y="{44 + i * 14}" width="{width - (8 if i in (1, 2) else 0)}" '
                     f'height="6" rx="2" fill="{fill}"{opacity}/>')
    parts.append(f'<rect x="256" y="44" width="78" height="10" rx="2" fill="{ink}"/>')
    for i, width in enumerate([116, 96, 108, 64]):
        parts.append(f'<rect class="ln" style="animation-delay:{i * 0.55:.2f}s" x="256" y="{64 + i * 13}" '
                     f'width="{width}" height="6" rx="2" fill="{ink}" opacity=".45"/>')
    rules = ".ln{animation:ln 6s steps(12,end) infinite;transform-box:fill-box;transform-origin:0 50%}"
    keyframes = "@keyframes ln{0%{transform:scaleX(0)}14%,86%{transform:scaleX(1)}94%,100%{transform:scaleX(0)}}"
    return "".join(parts), rules, keyframes


def tem_art(t):
    ink, paper = t["accent_ink"], t["paper"]
    parts = [
        '<clipPath id="map"><rect x="200" y="18" width="184" height="96" rx="6"/></clipPath>',
        f'<rect x="200" y="18" width="184" height="96" rx="6" fill="{paper}"/>',
        f'<g clip-path="url(#map)" fill="none" stroke="{ink}" stroke-opacity=".22" stroke-width="7" stroke-linecap="round">'
        '<path d="M190 72C240 60 300 96 394 70"/><path d="M262 10 296 124"/><path d="M336 10C322 56 356 80 342 124"/>'
        '<path d="M190 30C226 42 236 30 258 20" stroke-width="4"/></g>',
        f'<rect x="200" y="18" width="184" height="96" rx="6" fill="none" stroke="{ink}" stroke-width="2"/>',
    ]
    pin = (f'<path d="M0 0C-3-6-10-10-10-18a10 10 0 0 1 20 0C10-10 3-6 0 0Z" fill="{ink}" stroke="{paper}" stroke-width="2"/>'
           f'<circle cx="0" cy="-18" r="4" fill="{t["accent"]}"/>')
    for i, (px, py) in enumerate([(238, 66), (300, 52), (354, 96)]):
        parts.append(f'<g transform="translate({px} {py})"><g class="pin" style="animation-delay:{i * 0.45:.2f}s">{pin}</g></g>')
    rules = ".pin{animation:pin 6s " + EASE + " infinite}"
    keyframes = ("@keyframes pin{0%{opacity:0;transform:translateY(-36px)}10%{opacity:1;transform:none}"
                 "14%{transform:translateY(-6px)}18%,86%{opacity:1;transform:none}94%,100%{opacity:0;transform:none}}")
    return "".join(parts), rules, keyframes


def tiny_art(t):
    ink, paper = t["accent_ink"], t["paper"]
    parts = [
        f'<rect x="232" y="14" width="152" height="56" rx="6" fill="{paper}" stroke="{ink}" stroke-width="2"/>',
        f'<rect x="241" y="23" width="38" height="38" rx="4" fill="{ink}"/>',
        f'<circle cx="260" cy="42" r="9" fill="none" stroke="{t["accent"]}" stroke-width="3"/>',
        f'<circle cx="260" cy="42" r="2.5" fill="{t["accent"]}"/>',
        f'<rect x="288" y="26" width="72" height="7" rx="2" fill="{ink}"/>',
        f'<rect x="288" y="39" width="46" height="5" rx="2" fill="{ink}" opacity=".4"/>',
        f'<rect x="288" y="53" width="86" height="5" rx="2.5" fill="{ink}" opacity=".2"/>',
        f'<rect class="prog" x="288" y="53" width="86" height="5" rx="2.5" fill="{t["accent"]}"/>',
        f'<rect x="200" y="82" width="184" height="32" rx="6" fill="{paper}" stroke="{ink}" stroke-width="2"/>',
    ]
    for i, bx in enumerate([210, 248]):
        parts += [
            f'<rect x="{bx}" y="91" width="26" height="14" rx="3" fill="none" stroke="{ink}" stroke-width="2"/>',
            f'<rect x="{bx + 26}" y="95" width="3" height="6" rx="1" fill="{ink}"/>',
            f'<rect class="batt" style="animation-delay:{-i * 2.3:.1f}s" x="{bx + 3}" y="94" width="20" height="8" rx="1" fill="{ink}"/>',
        ]
    for i, height in enumerate([14, 9, 16, 11, 13]):
        parts.append(f'<rect class="eq" style="animation-duration:{0.5 + i * 0.13:.2f}s" x="{300 + i * 8}" '
                     f'y="{106 - height}" width="5" height="{height}" rx="1" fill="{ink}"/>')
    parts.append(f'<path d="M358 91v14l12-7z" fill="{ink}"/>')
    rules = (".prog{animation:prog 9s linear infinite;transform-box:fill-box;transform-origin:0 50%}"
             ".batt{animation:batt 6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:0 50%}"
             ".eq{animation:eq .6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 100%}")
    keyframes = ("@keyframes prog{from{transform:scaleX(0)}}@keyframes batt{from{transform:scaleX(.3)}}"
                 "@keyframes eq{from{transform:scaleY(.3)}}")
    return "".join(parts), rules, keyframes


def gtag_art(t):
    ink, paper = t["accent_ink"], t["paper"]
    parts = [
        f'<rect x="200" y="18" width="184" height="96" rx="6" fill="{paper}" stroke="{ink}" stroke-width="2"/>',
        mono(212, 37, "gtag('event')", 10.5, ink, weight=700),
        f'<line x1="210" y1="104" x2="374" y2="104" stroke="{ink}" stroke-width="2"/>',
    ]
    for i, height in enumerate([18, 28, 24, 40, 50, 60]):
        fill = t["accent"] if i == 5 else ink
        parts.append(f'<rect class="bar" style="animation-delay:{i * 0.12:.2f}s" x="{216 + i * 26}" y="{104 - height}" '
                     f'width="16" height="{height}" rx="2" fill="{fill}" stroke="{ink}" stroke-width="2"/>')
    rules = ".bar{animation:bar 6s " + EASE + " infinite;transform-box:fill-box;transform-origin:50% 100%}"
    keyframes = "@keyframes bar{0%{transform:scaleY(0)}16%,86%{transform:scaleY(1)}94%,100%{transform:scaleY(0)}}"
    return "".join(parts), rules, keyframes


def rubik_art(t):
    ink = t["accent_ink"]
    size = 54
    ax, ay = 292, 12
    a = (0.866 * size, 0.5 * size)
    b = (-0.866 * size, 0.5 * size)
    d = (0, size)

    def add(*vectors):
        return (sum(v[0] for v in vectors), sum(v[1] for v in vectors))

    A = (ax, ay)
    body = [A, add(A, a), add(A, a, d), add(A, a, b, d), add(A, b, d), add(A, b)]
    parts = [f'<polygon points="{" ".join(f"{fmt(px)},{fmt(py)}" for px, py in body)}" fill="{ink}" '
             f'stroke="{ink}" stroke-width="4" stroke-linejoin="round"/>']
    colors = [t["paper"], t["accent"], t["mid"]]
    faces = [(A, a, b, 0), (add(A, b), a, d, 1), (add(A, a, b), (-b[0], -b[1]), d, 2)]
    rng = random.Random(7)
    used = set()
    margin = 0.09
    for origin, e1, e2, solved in faces:
        for i in range(3):
            for j in range(3):
                corners = [(i + margin, j + margin), (i + 1 - margin, j + margin),
                           (i + 1 - margin, j + 1 - margin), (i + margin, j + 1 - margin)]
                points = " ".join(
                    f"{fmt(origin[0] + u / 3 * e1[0] + v / 3 * e2[0])},{fmt(origin[1] + u / 3 * e1[1] + v / 3 * e2[1])}"
                    for u, v in corners)
                scrambled = rng.randrange(3)
                attrs = ""
                if scrambled != solved:
                    used.add((scrambled, solved))
                    attrs = f' class="k{scrambled}{solved}" style="animation-delay:{rng.uniform(0, 0.9):.2f}s"'
                parts.append(f'<polygon points="{points}" fill="{colors[solved]}"{attrs}/>')
    rules = "".join(f".k{s}{c}{{animation:k{s}{c} 7s ease-in-out infinite}}" for s, c in sorted(used))
    keyframes = "".join(
        f"@keyframes k{s}{c}{{0%,30%{{fill:{colors[s]}}}36%,86%{{fill:{colors[c]}}}92%,100%{{fill:{colors[s]}}}}}"
        for s, c in sorted(used))
    return "".join(parts), rules, keyframes


PROJECTS = [
    ("perai-anota", ("Peraí,", "Anota!"), "monitor", "desktop · open source · 2026",
     "App de notas local-first no espírito do Notion: páginas aninhadas, workspaces, busca e servidor MCP "
     "para assistentes de IA. Sem servidor, sem conta, sem telemetria.",
     ["Rust", "Tauri", "React", "TypeScript", "SQLite", "MCP"], perai_art),
    ("tem-pe-aqui", ("Tem Pé", "Aqui"), "pin", "web · pwa · 2026",
     "Mapa colaborativo para registrar onde uma planta está crescendo (arruda, boldo, pitanga, PANC) "
     "e achar a mais próxima.",
     ["Next.js", "Supabase", "PostGIS", "Leaflet"], tem_art),
    ("tiny-deck", ("Tiny", "Deck"), "monitor", "windows · open source · 2026",
     "Widget na barra de tarefas do Windows com a bateria dos dispositivos Bluetooth e a música tocando, "
     "com capa do álbum e controles de mídia.",
     ["C#", "WPF", ".NET 10", "Windows 10/11"], tiny_art),
    ("laravel-gtag", ("Laravel", "Gtag"), "package", "pacote laravel · 2024",
     "Google Analytics via gtag.js em apps Laravel: páginas, eventos e métricas. 439+ instalações no Packagist.",
     ["PHP", "Laravel", "Packagist"], gtag_art),
    ("rubiks-solver", ("Rubik's", "Solver"), "cube", "web · 3d · 2026",
     "Resolve o cubo mágico em 3D, com validação do estado e reprodução da solução passo a passo.",
     ["Next.js", "React Three Fiber"], rubik_art),
]


def projects():
    w, h, thumb = HALF - SHADOW, PROJECT_H, 130
    for slug, name, icon_name, label, description, stack, art in PROJECTS:
        lines = wrap(description, 13, w - 48)
        assert len(lines) <= 4, (slug, lines)

        def draw(t, name=name, icon_name=icon_name, label=label, lines=lines, stack=stack, art=art):
            markup, rules, keyframes = art(t)
            chip_markup, bottom = chips(24, 262, stack, t, w - 20)
            assert bottom <= h - 16, (name, bottom)
            parts = [
                motion(rules, keyframes),
                tile(0, 0, w, h, t),
                clip("card", 0, 0, w, h),
                f'<g clip-path="url(#card)"><rect width="{w}" height="{thumb}" fill="{t["accent"]}"/>{markup}</g>',
                f'<line x1="1" y1="{thumb}" x2="{w - 1}" y2="{thumb}" stroke="{t["line"]}" stroke-width="2"/>',
                text(22, 64, name[0], 28, t["accent_ink"], weight=700, family=DISPLAY, spacing=-1.2),
                text(22, 98, name[1], 28, t["accent_ink"], weight=700, family=DISPLAY, spacing=-1.2),
                tag(24, thumb + 32, label, t, icon_name),
            ]
            parts += [text(24, 190 + i * 19, line, 13, t["muted"]) for i, line in enumerate(lines)]
            parts.append(chip_markup)
            return "".join(parts)

        title = f'{" ".join(name)} ({label}). {description} Stack: {", ".join(stack)}.'
        save(f"project-{slug}", HALF, h + SHADOW, title, draw)


# ---------------------------------------------------------------- experience

EXPERIENCE = [
    ("briefcase", "Jul 2024 — Jul 2026", "Desenvolvedor Full Stack · DevSquad", [
        "PHPStan nível 7 e testes com PHPUnit/Pest em 4 projetos, rodando no Bitbucket Pipelines a cada PR.",
        "Busca com Typesense e Laravel Scout no TaxBuzz: de ~9s para 250ms.",
        "Filas com Redis e Horizon para processar imagens e vídeos (WebP, S3) no Kwillt.",
        "Lighthouse do Kwillt: 98 em acessibilidade, 100 em boas práticas, 92 em SEO.",
        "Chatbot de contabilidade com RAG, Qdrant e ferramentas MCP.",
    ]),
    ("briefcase", "Mar 2022 — Jun 2024", "Desenvolvedor Backend · Agência Make Web", [
        "Migração de 50+ sites legados para PHP 8.3: chamados de erro caíram para quase zero.",
        "Deploy automatizado com Git Hooks e Husky: de ~4h para ~3min.",
        "CMS reutilizável com Laravel, Livewire, Tailwind e Filament.",
    ]),
    ("cap", "2022 — 2024", "Tecnólogo em ADS · FACENS", []),
    ("cap", "2020 — 2021", "Técnico em ADS · ETEC Fernando Prestes", []),
]


def experience():
    w = WIDE - SHADOW
    content_x, size, lh = 232, 13, 20
    layout, y = [], 0
    for item in EXPERIENCE:
        bullets = [wrap(b, size, w - content_x - 24 - 20) for b in item[3]]
        height = 64 if not bullets else 56 + sum(len(b) for b in bullets) * lh + (len(bullets) - 1) * 4 + 18
        layout.append((y, height, item, bullets))
        y += height
    h = y

    def draw(t):
        parts = [tile(0, 0, w, h, t)]
        for top, height, (icon_name, dates, title, _), bullets in layout:
            if top:
                parts.append(f'<line x1="2" y1="{top}" x2="{w - 2}" y2="{top}" stroke="{t["line"]}" stroke-width="2"/>')
            parts.append(icon(icon_name, 24, top + 26, 14, t["muted"]))
            parts.append(text(46, top + 38, dates, 12, t["muted"], weight=700))
            parts.append(text(content_x, top + 39, title, 17, t["ink"], weight=700, family=DISPLAY, spacing=-0.4))
            by = top + 64
            for lines in bullets:
                parts.append(text(content_x, by, "→", size, t["accent"], weight=700))
                for line in lines:
                    parts.append(text(content_x + 20, by, line, size, t["muted"]))
                    by += lh
                by += 4
        return "".join(parts)

    title = " ".join(f"{dates}: {title}. " + " ".join(bullets) for _, dates, title, bullets in EXPERIENCE)
    save("experience", WIDE, h + SHADOW, title, draw)


# ---------------------------------------------------------------- stack

STACK = [
    ("server", "Backend", ["PHP", "Laravel", "Livewire", "Filament", "Python", "Node.js", "APIs REST"]),
    ("layout", "Frontend", ["TypeScript", "React", "Alpine.js", "Tailwind CSS"]),
    ("database", "Dados & busca", ["MySQL", "SQLite", "Redis", "Typesense", "Qdrant", "Embeddings"]),
    ("shield", "Qualidade & DevOps", ["PHPStan", "Pest", "PHPUnit", "Docker", "GitHub Actions", "AWS S3"]),
    ("sparkles", "IA", ["LLMs", "RAG", "MCP", "Anthropic API", "OpenAI API", "Gemini API"]),
]


def stack():
    w, row_h, top = WIDE - SHADOW, 46, 18
    h = top * 2 + row_h * len(STACK) - 10

    def draw(t):
        parts = [
            motion(".chip{animation:chip 9s " + EASE + " infinite}",
                   "@keyframes chip{0%,6%,100%{transform:none}3%{transform:translateY(-3px)}}"),
            tile(0, 0, w, h, t),
        ]
        for i, (icon_name, label, items) in enumerate(STACK):
            y = top + i * row_h
            if i:
                parts.append(f'<line x1="24" y1="{y - 6}" x2="{w - 24}" y2="{y - 6}" stroke="{t["line"]}" '
                             f'stroke-width="1.5" stroke-dasharray="2 5" stroke-linecap="round" opacity=".5"/>')
            parts.append(icon(icon_name, 24, y + 8, 16, t["ink"]))
            parts.append(text(50, y + 21, label, 13, t["ink"], weight=700, family=DISPLAY))
            markup, _ = chips(232, y + 4, items, t, w - 20, size=12, gap=8)
            parts.append(f'<g class="chip" style="animation-delay:{i * 0.35:.2f}s">{markup}</g>')
        return "".join(parts)

    title = "Stack. " + " ".join(f"{label}: {', '.join(items)}." for _, label, items in STACK)
    save("stack", WIDE, h + SHADOW, title, draw)


# ---------------------------------------------------------------- contact

JOKES = [
    "Quack! Me explica o bug que eu escuto. Funciona, juro.",
    "Contrata ele. Eu vou junto, sem custo adicional.",
    "Sexta-feira às 18h? Deploy? Quack, não.",
    "Funciona na minha máquina. E eu nem tenho máquina.",
]

DUCK = (
    '<path fill="{a}" d="M24 74 L8 50 L38 62 Z"/><ellipse fill="{a}" cx="60" cy="80" rx="46" ry="24"/>'
    '<path fill="{a}" d="M36 80 Q56 64 78 80 Q58 96 36 80 Z"/><circle fill="{a}" cx="78" cy="42" r="24"/>'
    '<path fill="{s}" d="M98 40 Q118 37 116 48 Q108 57 96 52 Z"/>'
    '<g class="eye"><circle fill="{s}" stroke-width="3" cx="84" cy="36" r="7.5"/>'
    '<circle fill="{i}" stroke="none" cx="82" cy="36" r="3.5"/></g>'
)


def contact():
    w, h = WIDE - SHADOW, 224
    email = "vitorbizarracontato@gmail.com"

    def draw(t):
        parts = [
            motion(".bob{animation:bob 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}"
                   ".eye{animation:eye 5s infinite;transform-box:fill-box;transform-origin:center}"
                   ".joke{animation:joke 16s infinite both}",
                   "@keyframes bob{50%{transform:translateY(-4px) rotate(-2deg)}}"
                   "@keyframes eye{0%,93%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}"
                   "@keyframes joke{0%{opacity:0}2%,23%{opacity:1}25%,100%{opacity:0}}"),
            tile(0, 0, w, h, t),
            text(32, 74, "Vamos conversar?", 38, t["ink"], weight=700, family=DISPLAY, spacing=-1.6),
            text(34, 108, "Aberto a vagas e projetos como Fullstack Engineer.", 14, t["muted"]),
        ]
        bw = text_width(email, 13) + 56
        parts += [
            f'<rect x="{34 + 4}" y="{138 + 4}" width="{fmt(bw)}" height="44" rx="10" fill="{t["shadow"]}"/>',
            f'<rect x="34" y="138" width="{fmt(bw)}" height="44" rx="10" fill="{t["accent"]}" stroke="{t["line"]}" stroke-width="2"/>',
            icon("mail", 52, 151, 18, t["accent_ink"], stroke_width=2.6),
            text(80, 165, email, 13, t["accent_ink"], weight=700),
        ]

        # Speech bubble, cycling through the site's duck jokes.
        bx, by, bwid, bh = 506, 24, 232, 72
        parts.append(f'<rect x="{bx}" y="{by}" width="{bwid}" height="{bh}" rx="12" fill="{t["surface"]}" '
                     f'stroke="{t["line"]}" stroke-width="2"/>')
        parts.append(f'<path d="M{bx + bwid - 70} {by + bh - 1}l10 14 6-14" fill="{t["surface"]}" '
                     f'stroke="{t["line"]}" stroke-width="2" stroke-linejoin="round"/>')
        parts.append(f'<rect x="{bx + bwid - 69}" y="{by + bh - 3}" width="15" height="4" fill="{t["surface"]}"/>')
        for i, joke in enumerate(JOKES):
            lines = wrap(joke, 12, bwid - 28)
            assert len(lines) <= 3, joke
            start = by + bh / 2 - (len(lines) - 1) * 9 + 4
            style = f"animation-delay:{i * 4}s" + ("" if i == 0 else ";opacity:0")
            body = "".join(text(bx + 14, start + k * 18, line, 12, t["ink"], weight=700) for k, line in enumerate(lines))
            parts.append(f'<g class="joke" style="{style}">{body}</g>')

        duck = DUCK.format(a=t["accent"], s=t["surface"], i=t["ink"])
        parts.append(f'<g transform="translate(676 104) scale(.9)"><g class="bob">'
                     f'<g transform="translate(124 0) scale(-1 1)" stroke="{t["line"]}" stroke-width="4" '
                     f'stroke-linejoin="round" stroke-linecap="round">{duck}</g></g></g>')
        return "".join(parts)

    save("contact", WIDE, h + SHADOW,
         f"Vamos conversar? Aberto a vagas e projetos como Fullstack Engineer. E-mail: {email}", draw)


if __name__ == "__main__":
    banner()
    links()
    sections()
    about()
    impact()
    projects()
    experience()
    stack()
    contact()
    print("ok")
