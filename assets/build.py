"""Draws the banner and the skill keys for the profile README.

GitHub shows SVGs without web fonts, so all text is converted to outlines.

    pip install fonttools brotli
    npm install @fontsource/barlow simple-icons
    python assets/build.py <folder that contains node_modules>
"""
import json
import subprocess
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent
ROOT = Path(sys.argv[1]).resolve()

THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", panel="#eef2f7", key="#fbfcfe", shine="#ffffff", base="#b4c0cd",
                  floor=("#dbe4ee", "#b9c7d6", "#a3b4c6"), slab=("#ffffff", "#c9d5e1", "#b3c2d1"),
                  rack=("#56677a", "#2d3947", "#1e2834"), bus="#7a8ea3"),
    "dark": dict(ink="#f0f6fc", soft="#9da7b1", panel="#141b24", key="#263241", shine="#3f5064", base="#05080c",
                 floor=("#223040", "#18222e", "#111a24"), slab=("#33465a", "#25333f", "#1b2630"),
                 rack=("#57687b", "#2f3c4b", "#1f2935"), bus="#7d8fa3"),
}

# label, icon, colour on light, colour on dark
SKILLS = [
    ("Systems", [
        ("Windows", "win", "#0078d4", "#4cb0ff"),
        ("Debian", "Debian", "#a81d33", "#f0607a"),
        ("Docker", "Docker", "#1d7fd1", "#5bb4ff"),
        ("Proxmox", "Proxmox", "#cf6500", "#ff9a3d"),
    ]),
    ("Network", [
        ("Cisco", "Cisco", "#0b7fa8", "#3cc3ec"),
        ("Fortinet", "Fortinet", "#d6281e", "#ff6a5f"),
        ("TCP/IP", "net", "#0f8a8a", "#4fd1c5"),
        ("DNS and DHCP", "globe", "#4169e1", "#8aa6ff"),
        ("VLANs", "switch", "#8a6a00", "#f2c230"),
        ("VPN and firewall", "shield", "#2a8a4a", "#5fe08a"),
        ("Routing", "route", "#7a4bc2", "#b79bff"),
        ("Wi-Fi", "wifi", "#b0407a", "#ff8fc0"),
    ]),
    ("Tools", [
        ("Bash", "Gnubash", "#3c7a2c", "#7ee06a"),
        ("SSH", "key", "#a35a00", "#ffb35c"),
        ("Python", "Python", "#3776ab", "#6cb0e8"),
        ("Git", "Git", "#de4c36", "#ff7a63"),
    ]),
]
SLABS = ["Debian", "Docker", "Proxmox", "win"]
CABLES = ["#f2c230", "#6bd8d0", "#6f8cff", "#ff8a4c"]

PER_LINE = 4

LINE = 'fill="none" stroke="{c}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
GLYPHS = {
    "win": '<path fill="{c}" d="M1 1h10.4v10.4H1zM12.6 1H23v10.4H12.6zM1 12.6h10.4V23H1zM12.6 12.6H23V23H12.6z"/>',
    "net": '<path fill="{c}" d="M8 1h8v7h-3v3h8v5h2v7h-8v-7h4v-3H5v3h4v7H1v-7h2v-5h8V8H8z"/>',
    "globe": f'<g {LINE}><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2c-6.500 6-6.500 14 0 20M12 2c6.500 6 6.500 14 0 20"/></g>',
    "switch": f'<g {LINE}><rect x="1" y="6" width="22" height="12" rx="2"/></g><path fill="{{c}}" d="M4.500 10h3v4h-3zM9 10h3v4H9zM13.500 10h3v4h-3z"/><circle cx="19.500" cy="12" r="1.300" fill="{{c}}"/>',
    "route": f'<g {LINE}><circle cx="4.500" cy="19" r="3"/><circle cx="19.500" cy="5" r="3"/><path d="M7.500 19H16a3.500 3.500 0 0 0 0-7H8a3.500 3.500 0 0 1 0-7h8.500"/></g>',
    "wifi": f'<g {LINE}><path d="M1.500 9.500a15 15 0 0 1 21 0M5 13.500a10 10 0 0 1 14 0M8.500 17a5 5 0 0 1 7 0"/></g><circle cx="12" cy="20.500" r="1.600" fill="{{c}}"/>',
    "key": f'<g {LINE}><circle cx="7.500" cy="16.500" r="5"/><path d="M11 13 21.500 2.500M17 7l3.500 3.500M14 10l2.500 2.500"/></g>',
    "shield": f'<g {LINE}><path d="M12 1.500 21 5v6.500c0 5.500-3.800 9.300-9 11-5.200-1.700-9-5.500-9-11V5zM8 12l3 3 5.500-6"/></g>',
}


def load(weight):
    font = TTFont(ROOT / f"node_modules/@fontsource/barlow/files/barlow-latin-{weight}-normal.woff2")
    return font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


BODY, BOLD = load(500), load(600)
logos = sorted({s[1] for _, row in SKILLS for s in row if s[1] not in GLYPHS})
found = json.loads(subprocess.check_output(
    ["node", "-e", "const s=require('simple-icons');console.log(JSON.stringify(Object.fromEntries("
     + json.dumps(logos) + ".map(k=>[k,s['si'+k].path]))))"], cwd=ROOT))
GLYPHS |= {k: '<path fill="{c}" d="' + d + '"/>' for k, d in found.items()}


def text(s, x, y, size, fill, font=BODY, middle=False):
    glyphs, cmap, upm = font
    k = size / upm
    names = [cmap[ord(c)] for c in s]
    if middle:
        x -= sum(glyphs[n].width for n in names) * k / 2
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def rect(x, y, w, h, fill, r):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}"/>'


def save(name, w, h, body, label):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{body}</svg>\n')


# --- Isometric server room ---------------------------------------------------
def p(x, y, z):
    return (x - y) * 0.866, (x + y) / 2 - z


def pts(points):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in points)


def poly(points, fill, extra=""):
    return f'<polygon points="{pts(points)}" fill="{fill}"{extra}/>'


def box(x, y, z, w, d, h, colours):
    top, left, right = colours
    return (poly([p(x, y, z + h), p(x + w, y, z + h), p(x + w, y + d, z + h), p(x, y + d, z + h)], top)
            + poly([p(x, y + d, z + h), p(x + w, y + d, z + h), p(x + w, y + d, z), p(x, y + d, z)], left)
            + poly([p(x + w, y, z + h), p(x + w, y + d, z + h), p(x + w, y + d, z), p(x + w, y, z)], right))


def server_room(c, dark):
    colours = {k: (d if dark else l) for _, row in SKILLS for _, k, l, d in row}
    xs = [4, 72, 140, 208]
    s = box(-24, -24, -12, 322, 250, 12, c["floor"])

    def cable(points, colour, width=4, cls=""):
        return f'<polyline{cls} points="{pts(points)}" fill="none" stroke="{colour}" stroke-width="{width}"/>'

    for x, colour in zip(xs, CABLES):
        s += cable([p(x + 28, 56, 0), p(x + 28, 140, 0)], colour)
    s += cable([p(32, 98, 0), p(236, 98, 0)], c["bus"])
    for i, x in enumerate(xs):
        s += cable([p(x + 28, 140, 0), p(x + 28, 56, 0)], "#ffffff", 4, f' class="d d{i}"')

    for i, x in enumerate(xs):
        s += box(x, 0, 0, 58, 56, 158, c["rack"])
        for u in range(9):
            z = 10 + u * 16

            def face(a, b, lo, hi, fill, extra=""):
                return poly([p(x + a, 56, z + lo), p(x + b, 56, z + lo), p(x + b, 56, z + hi), p(x + a, 56, z + hi)], fill, extra)

            blank, n = u % 4 == i, (u * 3 + i * 5) % 7
            s += face(5, 53, 0, 12, "#0f161e" if blank else "#435365")
            s += face(9, 30, 5, 7, "#263442" if blank else "#24303d")
            s += face(37, 41, 4, 8, "#5fe08a" if n > 1 else CABLES[i], f' class="l l{n % 4}"' if n % 2 else "")
            s += face(45, 49, 4, 8, CABLES[i] if n > 3 else "#5fe08a", f' class="l l{n % 3}"' if n % 3 == 0 else "")

    for x, key in zip(xs, SLABS):
        s += box(x, 140, 0, 58, 58, 16, c["slab"])
        ox, oy = p(x + 11, 151, 16)
        s += f'<g transform="matrix(1.299 .75 -1.299 .75 {ox:.1f} {oy:.1f})">{GLYPHS[key].replace("{c}", colours[key])}</g>'
    return s


CSS = ("<style>.l{animation:l 1.7s steps(1) infinite}.l1{animation-duration:2.3s}.l2{animation-duration:1.1s}"
       ".l3{animation-duration:2.9s}@keyframes l{0%,55%{opacity:1}60%,85%{opacity:.2}}"
       ".d{stroke-dasharray:12 400;animation:d 3s linear infinite}.d1{animation-delay:.8s}.d2{animation-delay:1.6s}"
       ".d3{animation-delay:2.3s}@keyframes d{0%{stroke-dashoffset:12}45%,to{stroke-dashoffset:-110}}"
       "@media(prefers-reduced-motion:reduce){.l,.d{animation:none}.d{stroke:none}}</style>")


# --- Skill keys ----------------------------------------------------------------
def key_cap(c, x, y, w, h, name, icon, colour, size, icon_size):
    s = rect(x, y, w, h, c["base"], 13)
    s += rect(x + 7, y + 3, w - 14, h - 18, c["shine"], 9) + rect(x + 7, y + 5, w - 14, h - 20, c["key"], 9)
    k = icon_size / 24
    s += f'<g transform="translate({x + w / 2 - icon_size / 2:g} {y + (h - 18) / 2 - icon_size + 9:g}) scale({k:.3f})">{GLYPHS[icon].replace("{c}", colour)}</g>'
    return s + text(name, x + w / 2, y + h - 33, size, c["ink"], BODY, True)


for theme, c in THEMES.items():
    dark = theme == "dark"
    label = "Slide. IT specialist apprentice for system integration"
    room = server_room(c, dark)

    body = CSS + rect(0, 0, 970, 420, c["panel"], 14)
    body += text("Slide", 46, 205, 104, c["ink"], BOLD)
    body += text("IT specialist apprentice", 48, 257, 25, c["ink"]) + text("for system integration", 48, 290, 25, c["ink"])
    body += text("Servers, networks and small tools", 48, 328, 18, c["soft"])
    save(f"banner-{theme}.svg", 970, 420, body + f'<g transform="translate(694 162) scale(.889)">{room}</g>', label)

    body = CSS + rect(0, 0, 480, 580, c["panel"], 14)
    body += text("Slide", 28, 94, 84, c["ink"], BOLD)
    body += text("IT specialist apprentice", 31, 132, 26, c["ink"]) + text("for system integration", 31, 164, 26, c["ink"])
    save(f"banner-{theme}-small.svg", 480, 580, body + f'<g transform="translate(212 318) scale(.87)">{room}</g>', label)

    names = ". ".join(f"{t}: " + ", ".join(s[0] for s in r) for t, r in SKILLS)
    lines = [(title if k == 0 else "", row[k:k + PER_LINE]) for title, row in SKILLS for k in range(0, len(row), PER_LINE)]
    body = ""
    for i, (title, row) in enumerate(lines):
        y, x0 = i * 132, 92 + i * 22
        body += text(title, 0, y + 58, 19, c["ink"], BOLD) if title else ""
        w = (970 - x0 - 10 * (PER_LINE - 1)) / PER_LINE
        for j, (name, icon, light_colour, dark_colour) in enumerate(row):
            body += key_cap(c, x0 + j * (w + 10), y, w, 122, name, icon, dark_colour if dark else light_colour, 17, 38)
    save(f"skills-{theme}.svg", 970, len(lines) * 132 - 10, body, names)

    body, y = "", 0
    for title, row in SKILLS:
        body += text(title, 1, y + 23, 23, c["ink"], BOLD)
        y += 38
        for j, (name, icon, light_colour, dark_colour) in enumerate(row):
            body += key_cap(c, j % 2 * 245, y + j // 2 * 142, 235, 132, name, icon, dark_colour if dark else light_colour, 21, 40)
        y += (len(row) + 1) // 2 * 142 + 18
    save(f"skills-{theme}-small.svg", 480, y - 28, body, names)


# --- Buttons below the project cards ------------------------------------------
BUTTONS = [
    ("dirtydisk", "Download DirtyDisk", "download", "#f2c230", "#17150d"),
    ("clipwraith", "Clipwraith pre-release", "download", "#5fcfc7", "#0c2625"),
    ("untraced", "Open untraced", "open", "#24406f", "#ffffff"),
]
ARROWS = {
    "download": "M12 3v12M6.500 9.500 12 15l5.500-5.500M4 20.500h16",
    "open": "M7 17 18 6M9 6h9v9",
}


def width(s, size):
    glyphs, cmap, upm = BOLD
    return sum(glyphs[cmap[ord(ch)]].width for ch in s) * size / upm


for name, label, arrow, fill, ink in BUTTONS:
    x = (320 - width(label, 20) - 32) / 2
    save(f"button-{name}.svg", 320, 52, rect(0, 0, 320, 52, fill, 12)
         + f'<path transform="translate({x:.1f} 15) scale(.92)" fill="none" stroke="{ink}" stroke-width="2.6" '
           f'stroke-linecap="round" stroke-linejoin="round" d="{ARROWS[arrow]}"/>'
         + text(label, x + 32, 33, 20, ink, BOLD), label)


# --- Certificates ---------------------------------------------------------------
def seal(c, x, y, colour):
    """Award ribbon with a check mark."""
    return (f'<g transform="translate({x} {y})"><path fill="{colour}" opacity=".55" d="M-17 14-26 50l14-5 9 11 7-36zM17 14l9 36-14-5-9 11-7-36z"/>'
            f'<circle r="29" fill="{colour}"/><circle r="22.500" fill="none" stroke="{c["panel"]}" stroke-width="2"/>'
            f'<path fill="none" stroke="{c["panel"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" d="M-10 1-3 8 11-7"/></g>')


for theme, c in THEMES.items():
    blue = "#3cc3ec" if theme == "dark" else "#0b7fa8"
    logo = GLYPHS["Cisco"].replace("{c}", blue)
    label = "Networking Basics, Cisco Networking Academy, completed November 2026"

    body = rect(0, 0, 970, 150, c["panel"], 14) + rect(28, 27, 96, 96, c["key"], 14)
    body += f'<g transform="translate(46 45) scale(2.5)">{logo}</g>'
    body += text("Networking Basics", 152, 70, 34, c["ink"], BOLD)
    body += text("Cisco Networking Academy", 153, 104, 20, c["soft"])
    body += text("Completed", 712, 70, 17, c["soft"]) + text("November 2026", 712, 98, 21, c["ink"], BOLD)
    save(f"certificate-{theme}.svg", 970, 150, body + seal(c, 908, 64, blue), label)

    body = rect(0, 0, 480, 210, c["panel"], 14) + rect(24, 24, 78, 78, c["key"], 12)
    body += f'<g transform="translate(37 37) scale(2.17)">{logo}</g>'
    body += text("Networking Basics", 24, 146, 35, c["ink"], BOLD)
    body += text("Cisco Networking Academy, Nov 2026", 25, 180, 21, c["soft"])
    save(f"certificate-{theme}-small.svg", 480, 210, body + seal(c, 422, 60, blue), label)
