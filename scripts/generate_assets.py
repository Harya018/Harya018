#!/usr/bin/env python3
"""
Generates every custom animated SVG used by the profile README.

    python scripts/generate_assets.py

All SVGs are self-contained (no external fonts, images or scripts) so they
render inside GitHub's <img> sandbox. Animations use CSS keyframes and SMIL,
both of which GitHub's image proxy passes through untouched.

Edit PALETTE or the CONTENT blocks below, re-run, commit the assets/ folder.
"""
from __future__ import annotations

import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# --------------------------------------------------------------------------
# Palette & type
# --------------------------------------------------------------------------
C = {
    "void": "#05070D",
    "ink": "#070B16",
    "navy": "#0B1A33",
    "navy2": "#0F2347",
    "line": "#1F2A44",
    "blue": "#1F6FEB",
    "sky": "#2FA8FF",
    "cyan": "#00D4FF",
    "ice": "#E6F1FF",
    "text": "#C9D7EE",
    "muted": "#8BA3C7",
    "dim": "#4A5F82",
    "amber": "#FFC857",
    "coral": "#FF6B8B",
    "green": "#3DDC97",
}
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'Fira Code', Consolas, Menlo, 'Liberation Mono', monospace"


def esc(s: str) -> str:
    return escape(s, {'"': "&quot;"})


def mono_w(s: str, size: float) -> float:
    """Approximate rendered width of monospace text."""
    return len(s) * size * 0.6


# --------------------------------------------------------------------------
# Shared building blocks
# --------------------------------------------------------------------------
def card(w: int, h: int, body: str, title: str, defs: str = "", style: str = "") -> str:
    """Rounded dark card with gradient, faint grid and a light sweeping the top edge."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
  <linearGradient id="cardbg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{C['navy']}"/>
    <stop offset=".55" stop-color="{C['ink']}"/>
    <stop offset="1" stop-color="{C['void']}"/>
  </linearGradient>
  <linearGradient id="edgeg" x1="0" x2="1">
    <stop offset="0" stop-color="{C['cyan']}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{C['cyan']}" stop-opacity=".9"/>
    <stop offset="1" stop-color="{C['cyan']}" stop-opacity="0"/>
  </linearGradient>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
    <path d="M28 0H0V28" fill="none" stroke="{C['sky']}" stroke-opacity=".045"/>
  </pattern>
  <clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
  <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  {defs}
</defs>
<style>
  .sans{{font-family:{SANS}}}
  .mono{{font-family:{MONO}}}
  .pre{{white-space:pre}}
  .edge{{animation:edge 7s linear infinite}}
  @keyframes edge{{from{{transform:translateX(0)}}to{{transform:translateX({w + 320}px)}}}}
  {style}
</style>
<g clip-path="url(#clip)">
  <rect width="{w}" height="{h}" fill="url(#cardbg)"/>
  <rect width="{w}" height="{h}" fill="url(#grid)"/>
  <rect class="edge" x="-320" y="0" width="320" height="2" fill="url(#edgeg)"/>
  {body}
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{C['line']}"/>
</svg>
"""


def chip(x: float, y: float, label: str, color: str, size: float = 11) -> tuple[float, str]:
    w = mono_w(label, size) + 24
    svg = (
        f'<g transform="translate({x:.1f},{y:.1f})">'
        f'<rect width="{w:.1f}" height="24" rx="12" fill="{color}" fill-opacity=".08" '
        f'stroke="{color}" stroke-opacity=".45"/>'
        f'<text x="{w / 2:.1f}" y="16" text-anchor="middle" class="mono" font-size="{size}" '
        f'fill="{color}">{esc(label)}</text></g>'
    )
    return w, svg


def chip_row(x: float, y: float, labels: list[str], color: str, gap: float = 8,
             center_in: float | None = None) -> str:
    widths = [mono_w(l, 11) + 24 for l in labels]
    total = sum(widths) + gap * (len(labels) - 1)
    if center_in is not None:
        x = (center_in - total) / 2
    out = []
    for label in labels:
        w, svg = chip(x, y, label, color)
        out.append(svg)
        x += w + gap
    return "".join(out)


def fade_in(begin: float, dur: float = 0.4) -> str:
    return f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>'


# --------------------------------------------------------------------------
# Section header bars
# --------------------------------------------------------------------------
HEADERS = [
    ("about", "01", "WHOAMI", "~/about"),
    ("experience", "02", "EXPERIENCE", "~/career"),
    ("stack", "03", "TECH STACK", "~/skills"),
    ("projects", "04", "FEATURED PROJECTS", "~/projects"),
    ("analytics", "05", "GITHUB ANALYTICS", "~/stats"),
]


def header(idx: str, title: str, path: str) -> str:
    w, h = 900, 60
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title.title())}">
<title>{esc(title.title())}</title>
<defs>
  <linearGradient id="bg" x1="0" x2="1">
    <stop offset="0" stop-color="{C['navy']}"/>
    <stop offset=".6" stop-color="{C['ink']}"/>
    <stop offset="1" stop-color="{C['void']}"/>
  </linearGradient>
  <linearGradient id="under" x1="0" x2="1">
    <stop offset="0" stop-color="{C['cyan']}"/>
    <stop offset=".45" stop-color="{C['blue']}" stop-opacity=".6"/>
    <stop offset="1" stop-color="{C['blue']}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="glint" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".09"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath>
</defs>
<style>
  .sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
  .glint{{animation:g 5.5s cubic-bezier(.6,0,.4,1) infinite}}
  @keyframes g{{0%{{transform:translateX(0)}}60%,100%{{transform:translateX({w + 260}px)}}}}
  .bar{{animation:bar 2.4s ease-in-out infinite;transform-origin:24px 30px}}
  @keyframes bar{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
  .dot{{animation:dot 1.8s ease-in-out infinite}}
  @keyframes dot{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
</style>
<g clip-path="url(#c)">
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  <rect class="glint" x="-260" width="260" height="{h}" fill="url(#glint)"/>
  <rect y="{h - 2}" width="{w}" height="2" fill="url(#under)"/>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{C['line']}"/>
<rect class="bar" x="22" y="18" width="3" height="24" rx="1.5" fill="{C['cyan']}"/>
<text x="38" y="36" class="mono" font-size="13" fill="{C['cyan']}">{idx}</text>
<text x="62" y="36" class="mono" font-size="13" fill="{C['dim']}">/</text>
<text x="78" y="37" class="sans" font-size="18" font-weight="700" letter-spacing="3.5" fill="{C['ice']}">{esc(title)}</text>
<circle class="dot" cx="{w - 34 - mono_w(path, 12):.0f}" cy="31" r="3.5" fill="{C['cyan']}"/>
<text x="{w - 24}" y="35" text-anchor="end" class="mono" font-size="12" fill="{C['muted']}">{esc(path)}</text>
</svg>
"""


# --------------------------------------------------------------------------
# About: terminal + neural core
# --------------------------------------------------------------------------
ABOUT_PROFILE = [
    ("university", "SRM Institute of Science & Technology"),
    ("major", "Computer Science · AI & Machine Learning"),
    ("role", "AI Builder Intern @ Razorpay"),
    ("based_in", "Chennai, India"),
    ("focus", "[ML, Deep Learning, NLP, Computer Vision]"),
    ("exploring", "[Agentic AI, Full-Stack Development]"),
    ("driven_by", "real-world intelligent systems"),
]


def about() -> str:
    w, h = 900, 380
    fs, lh, x0, y0 = 13.5, 24, 44, 88
    cw = fs * 0.6
    parts: list[str] = []

    # terminal window
    parts.append(
        f'<rect x="20" y="20" width="548" height="340" rx="12" fill="{C["void"]}" fill-opacity=".78" stroke="{C["line"]}"/>'
        f'<path d="M20 32a12 12 0 0 1 12-12h524a12 12 0 0 1 12 12v24H20z" fill="{C["navy"]}" fill-opacity=".9"/>'
        f'<line x1="20" y1="56" x2="568" y2="56" stroke="{C["line"]}"/>'
        f'<circle cx="40" cy="38" r="5.5" fill="#FF5F57" fill-opacity=".85"/>'
        f'<circle cx="58" cy="38" r="5.5" fill="#FEBC2E" fill-opacity=".85"/>'
        f'<circle cx="76" cy="38" r="5.5" fill="#28C840" fill-opacity=".85"/>'
        f'<text x="294" y="42" text-anchor="middle" class="mono" font-size="11.5" fill="{C["muted"]}">harya@srm: ~/profile</text>'
    )

    def prompt_line(y: float, cmd: str, begin: float, cid: str) -> str:
        prefix_len = len("harya@srm:~$ ")
        full = prefix_len + len(cmd)
        steps = list(range(prefix_len, full + 1))
        values = ";".join(f"{s * cw + 2:.1f}" for s in steps)
        key_times = ";".join(f"{i / (len(steps) - 1):.3f}" for i in range(len(steps)))
        dur = max(0.35, len(cmd) * 0.065)
        return (
            f'<clipPath id="{cid}"><rect x="{x0 - 2}" y="{y - 17}" height="24" width="{prefix_len * cw + 2:.1f}">'
            f'<animate attributeName="width" values="{values}" keyTimes="{key_times}" calcMode="discrete" '
            f'begin="{begin:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
            f'<g opacity="0">{fade_in(begin - 0.25, 0.2)}'
            f'<text x="{x0}" y="{y}" class="mono pre" font-size="{fs}" clip-path="url(#{cid})" xml:space="preserve">'
            f'<tspan fill="{C["cyan"]}">harya@srm</tspan><tspan fill="{C["dim"]}">:</tspan>'
            f'<tspan fill="{C["sky"]}">~</tspan><tspan fill="{C["dim"]}">$ </tspan>'
            f'<tspan fill="{C["ice"]}">{esc(cmd)}</tspan></text></g>'
        ), begin + dur

    t = 0.5
    y = y0
    svg, t = prompt_line(y, "whoami", t, "c0")
    parts.append(svg)
    y += lh
    t += 0.15
    parts.append(
        f'<g opacity="0">{fade_in(t)}<text x="{x0}" y="{y}" class="mono pre" font-size="{fs}" xml:space="preserve">'
        f'<tspan fill="{C["ice"]}" font-weight="700">Harya C R</tspan>'
        f'<tspan fill="{C["dim"]}">   # CS engineering student · AI &amp; ML</tspan></text></g>'
    )
    y += lh + 6
    t += 0.5
    svg, t = prompt_line(y, "cat profile.yaml", t, "c1")
    parts.append(svg)
    t += 0.15
    for key, val in ABOUT_PROFILE:
        y += lh
        parts.append(
            f'<g opacity="0">{fade_in(t, 0.3)}'
            f'<text x="{x0 + 14}" y="{y}" class="mono" font-size="{fs}" fill="{C["sky"]}">{esc(key)}</text>'
            f'<text x="{x0 + 14 + 11 * cw:.1f}" y="{y}" class="mono" font-size="{fs}" fill="{C["dim"]}">:</text>'
            f'<text x="{x0 + 14 + 13 * cw:.1f}" y="{y}" class="mono" font-size="{fs}" fill="{C["text"]}">{esc(val)}</text></g>'
        )
        t += 0.2
    y += lh + 6
    t += 0.2
    cursor_x = x0 + len("harya@srm:~$ ") * cw
    parts.append(
        f'<g opacity="0">{fade_in(t, 0.2)}'
        f'<text x="{x0}" y="{y}" class="mono pre" font-size="{fs}" xml:space="preserve">'
        f'<tspan fill="{C["cyan"]}">harya@srm</tspan><tspan fill="{C["dim"]}">:</tspan>'
        f'<tspan fill="{C["sky"]}">~</tspan><tspan fill="{C["dim"]}">$ </tspan></text>'
        f'<rect x="{cursor_x:.1f}" y="{y - 13}" width="8" height="16" fill="{C["cyan"]}">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.05s" repeatCount="indefinite"/></rect></g>'
    )

    # neural core panel
    layers_x = [618, 688, 758, 828]
    counts = [3, 4, 4, 2]
    cy = 200
    gap = 52
    nodes = [[(lx, cy + (i - (n - 1) / 2) * gap) for i in range(n)] for lx, n in zip(layers_x, counts)]

    parts.append(
        f'<text x="598" y="44" class="mono" font-size="11" fill="{C["muted"]}">neural.core</text>'
        f'<text x="876" y="44" text-anchor="end" class="mono" font-size="11" fill="{C["dim"]}">forward pass</text>'
        f'<line x1="598" y1="56" x2="876" y2="56" stroke="{C["line"]}"/>'
    )
    edges = []
    for a, b in zip(nodes, nodes[1:]):
        for (x1, y1) in a:
            for (x2, y2) in b:
                edges.append(f'<line x1="{x1}" y1="{y1:.0f}" x2="{x2}" y2="{y2:.0f}"/>')
    parts.append(f'<g stroke="{C["sky"]}" stroke-opacity=".16" stroke-width="1">{"".join(edges)}</g>')

    rng = random.Random(7)
    pulses = []
    for k in range(10):
        pts = [rng.choice(layer) for layer in nodes]
        d = "M" + " L".join(f"{x},{y:.0f}" for x, y in pts)
        begin = k * 0.42
        pulses.append(
            f'<circle r="2.6" fill="{C["cyan"]}" opacity="0" filter="url(#glow)">'
            f'<animateMotion path="{d}" dur="2.4s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.85;1" dur="2.4s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    parts.append("".join(pulses))

    for li, layer in enumerate(nodes):
        for ni, (x, y) in enumerate(layer):
            b = rng.uniform(0, 2.4)
            parts.append(
                f'<circle cx="{x}" cy="{y:.0f}" r="8" fill="{C["navy"]}" stroke="{C["cyan"]}" stroke-opacity=".7" stroke-width="1.3"/>'
                f'<circle cx="{x}" cy="{y:.0f}" r="3.4" fill="{C["cyan"]}">'
                f'<animate attributeName="opacity" values=".25;1;.25" dur="2.4s" begin="{b:.2f}s" repeatCount="indefinite"/></circle>'
            )
    for (x, y), label in zip(nodes[-1], ["build", "ship"]):
        parts.append(f'<text x="{x + 16}" y="{y + 4:.0f}" class="mono" font-size="11" fill="{C["cyan"]}">{label}</text>')
    for (x, y), label in zip(nodes[0], ["data", "code", "ideas"]):
        parts.append(f'<text x="{x - 14}" y="{y + 4:.0f}" text-anchor="end" class="mono" font-size="10" fill="{C["dim"]}">{label}</text>')

    parts.append(
        f'<line x1="598" y1="318" x2="876" y2="318" stroke="{C["line"]}"/>'
        f'<circle cx="604" cy="340" r="4" fill="{C["green"]}">'
        f'<animate attributeName="opacity" values="1;.3;1" dur="1.8s" repeatCount="indefinite"/></circle>'
        f'<circle cx="604" cy="340" r="4" fill="none" stroke="{C["green"]}">'
        f'<animate attributeName="r" values="4;11" dur="1.8s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".7;0" dur="1.8s" repeatCount="indefinite"/></circle>'
        f'<text x="618" y="344" class="mono" font-size="11" fill="{C["muted"]}">online · Chennai, IN</text>'
    )

    return card(w, h, "".join(parts),
                "whoami: Harya C R, Computer Science (AI & ML) student at SRM Institute of Science and Technology, "
                "AI Builder Intern at Razorpay, based in Chennai, India")


# --------------------------------------------------------------------------
# Experience
# --------------------------------------------------------------------------
EXPERIENCE = {
    "role": "AI Builder Intern",
    "company": "Razorpay",
    "bullets": [
        "Working on AI-powered systems and intelligent applications",
        "Exploring practical applications of Agentic AI",
        "Building solutions across AI, automation and software engineering",
    ],
    "chips": ["Agentic AI", "AI Systems", "Automation", "Software Engineering"],
}


def experience() -> str:
    w, h = 900, 290
    style = """
      .flow{stroke-dasharray:4 8;animation:flow 1.2s linear infinite}
      @keyframes flow{to{stroke-dashoffset:-24}}
      .b{opacity:0;animation:in .6s cubic-bezier(.2,.7,.2,1) forwards}
      @keyframes in{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:translateX(0)}}
    """
    p: list[str] = []
    # timeline spine
    p.append(
        f'<line class="flow" x1="52" y1="20" x2="52" y2="270" stroke="{C["blue"]}" stroke-width="2" stroke-linecap="round" stroke-opacity=".7"/>'
    )
    for begin in (0, 1.2):
        p.append(
            f'<circle cx="52" cy="70" r="8" fill="none" stroke="{C["cyan"]}" stroke-width="1.5">'
            f'<animate attributeName="r" values="8;28" dur="2.4s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".8;0" dur="2.4s" begin="{begin}s" repeatCount="indefinite"/></circle>'
        )
    p.append(
        f'<circle cx="52" cy="70" r="9" fill="{C["navy"]}" stroke="{C["cyan"]}" stroke-width="2"/>'
        f'<circle cx="52" cy="70" r="4" fill="{C["cyan"]}" filter="url(#glow)"/>'
    )
    # role + company
    p.append(
        f'<text x="86" y="66" class="sans" font-size="27" font-weight="700" fill="{C["ice"]}">{esc(EXPERIENCE["role"])}</text>'
        f'<text x="86" y="96" class="sans" font-size="17" font-weight="600" fill="{C["cyan"]}">{esc(EXPERIENCE["company"])}</text>'
    )
    # current pill
    p.append(
        f'<rect x="770" y="40" width="106" height="28" rx="14" fill="{C["green"]}" fill-opacity=".08" stroke="{C["green"]}" stroke-opacity=".5"/>'
        f'<circle cx="790" cy="54" r="4" fill="{C["green"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'<text x="802" y="58.5" class="mono" font-size="11.5" letter-spacing="1.5" fill="{C["green"]}">CURRENT</text>'
    )
    p.append(
        f'<linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="{C["blue"]}" stop-opacity=".8"/>'
        f'<stop offset="1" stop-color="{C["blue"]}" stop-opacity="0"/></linearGradient>'
        f'<rect x="86" y="120" width="560" height="1" fill="url(#rule)"/>'
    )
    # bullets
    for i, text in enumerate(EXPERIENCE["bullets"]):
        y = 156 + i * 32
        p.append(
            f'<g class="b" style="animation-delay:{0.4 + i * 0.35:.2f}s">'
            f'<path d="M88 {y - 10}l7 5-7 5z" fill="{C["cyan"]}"/>'
            f'<text x="106" y="{y}" class="sans" font-size="15.5" fill="{C["text"]}">{esc(text)}</text></g>'
        )
    p.append(chip_row(86, 244, EXPERIENCE["chips"], C["sky"]))

    # agent-loop orbit (decor)
    ox, oy = 790, 176
    p.append(
        f'<circle cx="{ox}" cy="{oy}" r="34" fill="none" stroke="{C["sky"]}" stroke-opacity=".22" stroke-dasharray="2 5"/>'
        f'<circle cx="{ox}" cy="{oy}" r="58" fill="none" stroke="{C["sky"]}" stroke-opacity=".14"/>'
        f'<circle cx="{ox}" cy="{oy}" r="20" fill="{C["navy"]}" stroke="{C["cyan"]}" stroke-opacity=".6"/>'
        f'<text x="{ox}" y="{oy + 4}" text-anchor="middle" class="mono" font-size="10" fill="{C["cyan"]}">agent</text>'
    )
    for r, dur, n, color in ((34, 6, 3, C["cyan"]), (58, 11, 4, C["blue"])):
        dots = "".join(
            f'<circle cx="{ox + r * math.cos(2 * math.pi * k / n):.1f}" cy="{oy + r * math.sin(2 * math.pi * k / n):.1f}" r="3.2" fill="{color}" filter="url(#glow)"/>'
            for k in range(n)
        )
        p.append(
            f'<g>{dots}<animateTransform attributeName="transform" type="rotate" from="0 {ox} {oy}" '
            f'to="{360 if r == 34 else -360} {ox} {oy}" dur="{dur}s" repeatCount="indefinite"/></g>'
        )
    labels = [("plan", ox - 70, oy - 62), ("act", ox + 62, oy - 50), ("observe", ox + 46, oy + 76)]
    for text, lx, ly in labels:
        p.append(f'<text x="{lx}" y="{ly}" class="mono" font-size="10" fill="{C["dim"]}">{text}</text>')

    return card(w, h, "".join(p),
                "Experience: AI Builder Intern at Razorpay (current). Working on AI-powered systems and intelligent "
                "applications; exploring practical applications of Agentic AI; building solutions across AI, "
                "automation and software engineering.", style=style)


# --------------------------------------------------------------------------
# Project 01: Bounded Agentic Checkout
# --------------------------------------------------------------------------
def checkout() -> str:
    w, h = 900, 360
    ny, nh = 150, 92
    mid = ny + nh / 2
    nodes = [  # x, width, tag, title, sub
        (24, 132, "AUTONOMOUS", "Buyer Agent", "LLM negotiator"),
        (204, 132, "LANGGRAPH", "Seller Agent", "LLM negotiator"),
        (384, 160, "ZERO-LLM", "Policy Gate", None),
        (592, 124, "TEST MODE", "Razorpay", None),
        (764, 112, "TAMPER-EVIDENT", "Audit Log", None),
    ]
    cyc = 7  # seconds per full deal cycle

    def kf(name: str, dx: float, a: float, b: float) -> str:
        """Packet travels dx pixels between a% and b% of the cycle."""
        return (f"@keyframes {name}{{0%,{a - 0.1:.1f}%{{transform:translateX(0);opacity:0}}"
                f"{a:.1f}%{{transform:translateX(0);opacity:1}}"
                f"{b:.1f}%{{transform:translateX({dx}px);opacity:1}}"
                f"{b + 0.1:.1f}%,100%{{transform:translateX({dx}px);opacity:0}}}}")

    def show(name: str, a: float, b: float) -> str:
        return (f"@keyframes {name}{{0%,{a - 0.1:.1f}%{{opacity:0}}{a:.1f}%,{b:.1f}%{{opacity:1}}"
                f"{b + 0.1:.1f}%,100%{{opacity:0}}}}")

    style = "\n".join([
        kf("o1", 48, 2, 11), kf("c1", -48, 14, 23), kf("o2", 48, 26, 35),
        kf("deal", 48, 40, 48), kf("pay", 48, 64, 71), kf("log", 48, 76, 83),
        show("t1", 2, 12), show("t2", 14, 24), show("t3", 26, 37),
        show("chk", 48, 61), show("ok", 61, 96), show("auth", 71, 96), show("row", 83, 96),
        "@keyframes gate{0%,60%{stroke-opacity:.55}62%{stroke-opacity:1}96%{stroke-opacity:1}100%{stroke-opacity:.55}}",
        "@keyframes halo{0%,60%{opacity:0}63%{opacity:.55}96%{opacity:.25}100%{opacity:0}}",
        "@keyframes dots{0%{opacity:.2}50%{opacity:1}100%{opacity:.2}}",
    ] + [
        f".{n}{{animation:{n} {cyc}s linear infinite}}"
        for n in ["o1", "c1", "o2", "deal", "pay", "log", "t1", "t2", "t3", "chk", "ok", "auth", "row", "halo"]
    ] + [
        f".gate{{animation:gate {cyc}s linear infinite}}",
        ".blink{animation:dots .9s ease-in-out infinite}",
    ])

    p: list[str] = []
    # header
    p.append(
        f'<text x="28" y="46" class="mono" font-size="11.5" letter-spacing="2" fill="{C["cyan"]}">PROJECT · 01</text>'
        f'<text x="28" y="80" class="sans" font-size="27" font-weight="700" letter-spacing="1" fill="{C["ice"]}">Bounded Agentic Checkout</text>'
        f'<text x="28" y="108" class="sans" font-size="15" fill="{C["muted"]}">Autonomous buyer agents negotiate. A deterministic Policy Gate decides whether money moves.</text>'
    )
    p.append(
        f'<rect x="716" y="30" width="160" height="26" rx="13" fill="{C["cyan"]}" fill-opacity=".08" stroke="{C["cyan"]}" stroke-opacity=".5"/>'
        f'<text x="796" y="47" text-anchor="middle" class="mono" font-size="10.5" letter-spacing="1.5" fill="{C["cyan"]}">AGENTIC · FINTECH</text>'
    )

    # connectors
    conn = []
    for (x1, w1, *_), (x2, *_r) in zip(nodes, nodes[1:]):
        if x1 == 24:  # buyer <-> seller: two lanes
            conn.append(f'<line x1="{x1 + w1}" y1="{mid - 11}" x2="{x2}" y2="{mid - 11}"/>')
            conn.append(f'<line x1="{x1 + w1}" y1="{mid + 11}" x2="{x2}" y2="{mid + 11}"/>')
        else:
            conn.append(f'<line x1="{x1 + w1}" y1="{mid}" x2="{x2}" y2="{mid}"/>')
    p.append(f'<g stroke="{C["sky"]}" stroke-opacity=".35" stroke-dasharray="3 4">{"".join(conn)}</g>')

    # gate halo
    gx, gw = nodes[2][0], nodes[2][1]
    p.append(
        f'<rect class="halo" x="{gx - 6}" y="{ny - 6}" width="{gw + 12}" height="{nh + 12}" rx="16" fill="none" '
        f'stroke="{C["cyan"]}" stroke-width="6" stroke-opacity=".35" filter="url(#glow)" opacity="0"/>'
    )
    # nodes
    for i, (x, nw, tag, title, sub) in enumerate(nodes):
        cx = x + nw / 2
        is_gate = i == 2
        stroke = C["cyan"] if is_gate else C["line"]
        cls = ' class="gate"' if is_gate else ""
        p.append(
            f'<rect{cls} x="{x}" y="{ny}" width="{nw}" height="{nh}" rx="12" fill="{C["navy"]}" fill-opacity=".75" '
            f'stroke="{stroke}" stroke-width="{1.6 if is_gate else 1}"/>'
            f'<text x="{cx}" y="{ny + 24}" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="1.2" fill="{C["dim"]}">{tag}</text>'
            f'<text x="{cx}" y="{ny + 50}" text-anchor="middle" class="sans" font-size="15.5" font-weight="700" fill="{C["ice"]}">{title}</text>'
        )
        if sub:
            p.append(f'<text x="{cx}" y="{ny + 72}" text-anchor="middle" class="mono" font-size="10.5" fill="{C["muted"]}">{sub}</text>')

    # gate status
    gcx = gx + gw / 2
    p.append(
        f'<text x="{gcx}" y="{ny + 74}" text-anchor="middle" class="mono" font-size="10.5" fill="{C["muted"]}">deterministic rules</text>'
        f'<g class="chk" opacity="0"><rect x="{gcx - 56}" y="{ny + nh + 10}" width="112" height="22" rx="11" fill="{C["amber"]}" fill-opacity=".1" stroke="{C["amber"]}" stroke-opacity=".6"/>'
        f'<text x="{gcx}" y="{ny + nh + 25}" text-anchor="middle" class="mono" font-size="10.5" letter-spacing="1" fill="{C["amber"]}">VALIDATING<tspan class="blink">…</tspan></text></g>'
        f'<g class="ok" opacity="0"><rect x="{gcx - 56}" y="{ny + nh + 10}" width="112" height="22" rx="11" fill="{C["green"]}" fill-opacity=".1" stroke="{C["green"]}" stroke-opacity=".6"/>'
        f'<text x="{gcx}" y="{ny + nh + 25}" text-anchor="middle" class="mono" font-size="10.5" letter-spacing="1" fill="{C["green"]}">APPROVED ✓</text></g>'
    )
    # razorpay status
    rx_, rw = nodes[3][0], nodes[3][1]
    rcx = rx_ + rw / 2
    p.append(
        f'<text x="{rcx}" y="{ny + 74}" text-anchor="middle" class="mono" font-size="10.5" fill="{C["muted"]}">payment</text>'
        f'<g class="auth" opacity="0"><rect x="{rcx - 50}" y="{ny + nh + 10}" width="100" height="22" rx="11" fill="{C["sky"]}" fill-opacity=".1" stroke="{C["sky"]}" stroke-opacity=".6"/>'
        f'<text x="{rcx}" y="{ny + nh + 25}" text-anchor="middle" class="mono" font-size="10.5" letter-spacing="1" fill="{C["sky"]}">AUTHORIZED</text></g>'
    )
    # audit rows
    ax, aw = nodes[4][0], nodes[4][1]
    for k, hsh in enumerate(["#a91f…", "#3c07…"]):
        p.append(f'<text x="{ax + 16}" y="{ny + 68 + k * 13}" class="mono" font-size="9.5" fill="{C["dim"]}">{hsh} ✓</text>')
    p.append(
        f'<g class="row" opacity="0"><rect x="{ax + 10}" y="{ny + nh + 10}" width="{aw - 20}" height="22" rx="11" fill="{C["cyan"]}" fill-opacity=".1" stroke="{C["cyan"]}" stroke-opacity=".6"/>'
        f'<text x="{ax + aw / 2}" y="{ny + nh + 25}" text-anchor="middle" class="mono" font-size="10.5" fill="{C["cyan"]}">+ #e5b2…</text></g>'
    )
    # negotiation ticker
    tx = 180
    for cls, label in (("t1", "offer →"), ("t2", "← counter"), ("t3", "accept →")):
        p.append(f'<text class="{cls} mono" opacity="0" x="{tx}" y="{ny - 12}" text-anchor="middle" font-size="10.5" fill="{C["sky"]}">{label}</text>')

    # packets
    def packet(cls: str, x: float, y: float, color: str) -> str:
        return (f'<circle class="{cls}" cx="{x}" cy="{y}" r="4.5" fill="{color}" filter="url(#glow)" opacity="0"/>')

    p.append(packet("o1", 156, mid - 11, C["cyan"]))
    p.append(packet("c1", 204, mid + 11, C["sky"]))
    p.append(packet("o2", 156, mid - 11, C["cyan"]))
    p.append(packet("deal", 336, mid, C["ice"]))
    p.append(packet("pay", 544, mid, C["green"]))
    p.append(packet("log", 716, mid, C["cyan"]))

    # thesis + chips
    p.append(
        f'<text x="{w / 2}" y="296" text-anchor="middle" class="mono" font-size="11.5" fill="{C["dim"]}">'
        f'LLMs frame the deal  ·  a zero-LLM gate decides if it is real  ·  every step is audited</text>'
    )
    p.append(chip_row(0, 314, ["LangGraph", "Policy Gate", "Razorpay Test Mode", "Hash-chained Audit Log",
                               "Red-team Tested"], C["sky"], center_in=w))

    return card(w, h, "".join(p),
                "Bounded Agentic Checkout: autonomous AI buyer agents negotiate with a LangGraph seller agent; a "
                "separate deterministic zero-LLM Policy Gate approves or rejects every payment decision before "
                "Razorpay test-mode payment; every step goes to a hash-chained audit log.", style=style)


# --------------------------------------------------------------------------
# Project 02: VARSHA
# --------------------------------------------------------------------------
def varsha() -> str:
    w, h = 440, 340
    rng = random.Random(11)
    drops = []
    for _ in range(30):
        x = rng.uniform(0, w)
        dur = rng.uniform(1.1, 2.2)
        delay = -rng.uniform(0, dur)
        length = rng.uniform(10, 20)
        drops.append(
            f'<line class="drop" x1="{x:.1f}" y1="-30" x2="{x - 3:.1f}" y2="{-30 + length:.1f}" '
            f'style="animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s"/>'
        )

    # risk curve
    xs = [24 + i * 28 for i in range(15)]
    base = [226, 221, 224, 214, 218, 206, 209, 198, 192, 186, 174, 160, 150, 142, 146]
    pts = list(zip(xs, base))
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    area = d + f" L{xs[-1]},236 L{xs[0]},236 Z"
    thr = 168
    # crossing point
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if y1 >= thr >= y2:
            cxp = x1 + (x2 - x1) * (y1 - thr) / (y1 - y2)
            break

    style = f"""
      .drop{{stroke:{C['sky']};stroke-opacity:.22;stroke-width:1.2;animation:fall linear infinite}}
      @keyframes fall{{to{{transform:translate(-14px,{h + 60}px)}}}}
      .curve{{stroke-dasharray:{length:.0f};animation:draw 6s ease-in-out infinite}}
      @keyframes draw{{0%{{stroke-dashoffset:{length:.0f};opacity:1}}55%,88%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}
      .area{{animation:area 6s ease-in-out infinite}}
      @keyframes area{{0%,40%{{opacity:0}}60%,88%{{opacity:1}}100%{{opacity:0}}}}
      .trig{{animation:trig 6s linear infinite}}
      @keyframes trig{{0%,47%{{opacity:0}}50%,88%{{opacity:1}}100%{{opacity:0}}}}
    """
    defs = (
        f'<linearGradient id="ag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["cyan"]}" stop-opacity=".28"/>'
        f'<stop offset="1" stop-color="{C["cyan"]}" stop-opacity="0"/></linearGradient>'
    )
    p = [f'<g>{"".join(drops)}</g>']
    p.append(
        f'<text x="24" y="42" class="mono" font-size="11.5" letter-spacing="2" fill="{C["cyan"]}">PROJECT · 02</text>'
        f'<text x="24" y="76" class="sans" font-size="28" font-weight="700" letter-spacing="4" fill="{C["ice"]}">VARSHA</text>'
        f'<text x="24" y="100" class="sans" font-size="15" font-weight="600" fill="{C["sky"]}">AI Parametric Insurance</text>'
        f'<text x="24" y="120" class="sans" font-size="13" fill="{C["muted"]}">for delivery partners</text>'
    )
    # cloud glyph
    p.append(
        f'<g transform="translate(360,40)" fill="none" stroke="{C["sky"]}" stroke-width="1.6" stroke-opacity=".8">'
        f'<path d="M8 30h36a10 10 0 0 0 0-20 14 14 0 0 0-27-3A11 11 0 0 0 8 30z"/>'
        f'<g stroke="{C["cyan"]}" stroke-linecap="round">'
        f'<line x1="16" y1="38" x2="13" y2="46"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></line>'
        f'<line x1="27" y1="38" x2="24" y2="46"><animate attributeName="opacity" values=".2;1;.2" dur="1.2s" repeatCount="indefinite"/></line>'
        f'<line x1="38" y1="38" x2="35" y2="46"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" begin=".4s" repeatCount="indefinite"/></line>'
        f'</g></g>'
    )
    # chart
    grid = "".join(f'<line x1="24" y1="{y}" x2="416" y2="{y}"/>' for y in (148, 192, 236))
    p.append(f'<g stroke="{C["line"]}" stroke-width="1">{grid}</g>')
    p.append(
        f'<line x1="24" y1="{thr}" x2="416" y2="{thr}" stroke="{C["amber"]}" stroke-opacity=".75" stroke-dasharray="5 5"/>'
        f'<text x="24" y="{thr - 6}" class="mono" font-size="10" fill="{C["amber"]}">trigger threshold</text>'
        f'<text x="416" y="252" text-anchor="end" class="mono" font-size="10" fill="{C["dim"]}">risk index · t →</text>'
        f'<path class="area" d="{area}" fill="url(#ag)" opacity="0"/>'
        f'<path class="curve" d="{d}" fill="none" stroke="{C["cyan"]}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>'
        f'<g class="trig" opacity="0">'
        f'<circle cx="{cxp:.1f}" cy="{thr}" r="5" fill="{C["amber"]}" filter="url(#glow)"/>'
        f'<circle cx="{cxp:.1f}" cy="{thr}" r="5" fill="none" stroke="{C["amber"]}">'
        f'<animate attributeName="r" values="5;18" dur="1.2s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".9;0" dur="1.2s" repeatCount="indefinite"/></circle>'
        f'<text x="{cxp + 4:.1f}" y="{thr + 26}" class="mono" font-size="10" fill="{C["amber"]}">→ claim event</text></g>'
    )
    p.append(chip_row(24, 268, ["Predictive ML", "Anomaly Detection"], C["sky"]))
    p.append(chip_row(24, 300, ["Risk Assessment", "Automated Claims"], C["sky"]))
    return card(w, h, "".join(p),
                "VARSHA: AI-based parametric insurance for delivery partners using predictive ML models, anomaly "
                "detection, risk assessment and automated claim processing concepts.", defs=defs, style=style)


# --------------------------------------------------------------------------
# Project 03: Jeeva Raksha
# --------------------------------------------------------------------------
def jeeva() -> str:
    w, h = 440, 340
    cx, cy, R = 336, 212, 78
    period = 4.0

    def polar(deg: float, r: float) -> tuple[float, float]:
        a = math.radians(deg)
        return cx + r * math.cos(a), cy + r * math.sin(a)

    p: list[str] = []
    p.append(
        f'<text x="24" y="42" class="mono" font-size="11.5" letter-spacing="2" fill="{C["cyan"]}">PROJECT · 03</text>'
        f'<text x="24" y="76" class="sans" font-size="28" font-weight="700" letter-spacing="3" fill="{C["ice"]}">JEEVA RAKSHA</text>'
        f'<text x="24" y="100" class="sans" font-size="15" font-weight="600" fill="{C["sky"]}">AI Rescue Dispatch</text>'
        f'<text x="24" y="120" class="sans" font-size="13" fill="{C["muted"]}">intelligent emergency response</text>'
    )
    feats = ["LLM severity triage", "Live GPS tracking", "Rescuer dispatch", "Vet &amp; shelter map"]
    for i, f in enumerate(feats):
        y = 164 + i * 28
        p.append(
            f'<path d="M26 {y - 9}l6 4.5-6 4.5z" fill="{C["cyan"]}"/>'
            f'<text x="40" y="{y}" class="sans" font-size="13.5" fill="{C["text"]}">{f}</text>'
        )
    p.append(f'<text x="24" y="304" class="mono" font-size="10.5" fill="{C["dim"]}">report → triage → dispatch → track</text>')

    # radar
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for r in (26, 52, R))
    p.append(
        f'<g fill="none" stroke="{C["sky"]}" stroke-opacity=".2">{rings}'
        f'<line x1="{cx - R}" y1="{cy}" x2="{cx + R}" y2="{cy}"/><line x1="{cx}" y1="{cy - R}" x2="{cx}" y2="{cy + R}"/></g>'
    )
    wedges = []
    for a0, a1, op in ((0, -10, .42), (-10, -24, .2), (-24, -46, .08)):
        x0, y0 = polar(a0, R)
        x1, y1 = polar(a1, R)
        wedges.append(f'<path d="M{cx} {cy}L{x0:.1f} {y0:.1f}A{R} {R} 0 0 0 {x1:.1f} {y1:.1f}Z" fill="{C["cyan"]}" fill-opacity="{op}"/>')
    lx, ly = polar(0, R)
    p.append(
        f'<g>{"".join(wedges)}<line x1="{cx}" y1="{cy}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="{C["cyan"]}" stroke-width="1.6"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{period}s" repeatCount="indefinite"/></g>'
    )
    # pings appear when the sweep passes them
    pings = [(40, 54, C["amber"], "HIGH"), (155, 64, C["coral"], "CRITICAL"), (262, 38, C["cyan"], "LOW")]
    for deg, r, color, label in pings:
        px, py = polar(deg, r)
        begin = deg / 360 * period
        anim = (f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.04;.5;.75;1" '
                f'dur="{period}s" begin="{begin:.2f}s" repeatCount="indefinite"/>')
        p.append(
            f'<g opacity="0">{anim}'
            f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{color}" stroke-opacity=".7" stroke-dasharray="3 3"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{color}" filter="url(#glow)"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="none" stroke="{color}">'
            f'<animate attributeName="r" values="4.5;15" dur="1s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".9;0" dur="1s" begin="{begin:.2f}s" repeatCount="indefinite"/></circle>'
            f'<text x="{px + (8 if px < cx + 40 else -8):.1f}" y="{py - 8:.1f}" text-anchor="{"start" if px < cx + 40 else "end"}" '
            f'class="mono" font-size="9" letter-spacing=".8" fill="{color}">{label}</text></g>'
        )
    p.append(
        f'<circle cx="{cx}" cy="{cy}" r="6" fill="{C["navy"]}" stroke="{C["cyan"]}" stroke-width="1.6"/>'
        f'<circle cx="{cx}" cy="{cy}" r="2.4" fill="{C["cyan"]}"/>'
        f'<text x="{cx}" y="{cy + R + 18}" text-anchor="middle" class="mono" font-size="10" fill="{C["dim"]}">dispatch radar</text>'
    )
    return card(w, h, "".join(p),
                "Jeeva Raksha: AI-powered rescue dispatch platform with LLM severity triage, live GPS tracking, "
                "rescuer dispatch and a focused vet and shelter map.")


# --------------------------------------------------------------------------
def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "headers").mkdir(exist_ok=True)
    files = {
        "about.svg": about(),
        "experience.svg": experience(),
        "project-checkout.svg": checkout(),
        "project-varsha.svg": varsha(),
        "project-jeeva-raksha.svg": jeeva(),
    }
    for slug, idx, title, path in HEADERS:
        files[f"headers/{slug}.svg"] = header(idx, title, path)
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"wrote assets/{name}")


if __name__ == "__main__":
    main()
