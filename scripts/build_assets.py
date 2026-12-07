#!/usr/bin/env python3
"""Builds the static SVG assets: hero, metrics, section headers, Profile.swift card, timeline,
impact cards, SDK contributions chart and contact banner.

Edit the data below and run:  python3 scripts/build_assets.py
The activity graphs are built separately by scripts/update_stats.py (daily, via GitHub Actions).
"""
import re
import textwrap
from xml.sax.saxutils import escape as esc

from theme import (ACCENT_GRADIENT, BG, BORDER, CYAN, DIM, LIME, MINT, MUTED, ORANGE, PINK, SURFACE,
                   TEAL, TEXT, YELLOW, panel, write_svg)

NAME = "Shubham Naidu"
KICKER = "iOS ENGINEER  ·  OPEN TO NEW ROLES"
TAGLINE = "iOS SDK & Mobile Platform Engineering"
TYPED = "building iOS SDKs, developer tools & AI agents"
PLATFORMS = "iOS  ·  Swift  ·  Objective-C  ·  Flutter  ·  React Native  ·  Expo"
LOCATION = "PUNE, INDIA"

METRICS = [
    ("7+", "Years building for iOS"),
    ("200+", "Public SDK commits"),
    ("13", "Public SDK repos"),
    ("~50%", "Fewer support escalations"),
]

SECTIONS = [
    ("intro", "01", "Introduction"),
    ("stack", "02", "Technology stack"),
    ("expertise", "03", "Engineering expertise"),
    ("experience", "04", "Experience"),
    ("impact", "05", "Impact"),
    ("projects", "06", "Featured projects"),
    ("opensource", "07", "Open-source contributions"),
    ("exploring", "08", "Currently exploring"),
    ("activity", "09", "GitHub activity"),
]

# (company, role, start, end, dates label, color). Years as decimals: Feb 2019 = 2019 + 1/12.
ROLES = [
    ("Medtronic", "Associate IT Developer", 2019 + 1 / 12, 2020 + 8 / 12, "Feb 2019 – Aug 2020", DIM),
    ("Cognizant", "Associate", 2020 + 8 / 12, 2022 + 8 / 12, "Sep 2020 – Aug 2022", MUTED),
    ("Siterecon", "iOS Developer", 2022 + 8 / 12, 2022 + 10 / 12, "Aug – Nov 2022", TEAL),
    ("WebEngage", "Software Engineer", 2022 + 10 / 12, 2026 + 10 / 12, "Nov 2022 – Oct 2026", CYAN),
]
NOW = 2026 + 340 / 365          # 7 Dec 2026: where the "open to new roles" marker sits
NOW_LABEL = "Dec 2026"

# Impact cards: (kicker, metric, title, description)
IMPACT = [
    ("SDK DEBUGGER", "~50%", "Fewer support escalations",
     "A real-time debugger for integrations, SDK health and event tracking lets support teams self-serve."),
    ("IN-APP MESSAGING", "25%", "Faster message rendering",
     "Re-architected In-App Messaging on WKWebView for rich, extensible layouts."),
    ("SDK PERFORMANCE", "30%", "Fewer network calls",
     "An SDK-level caching layer removes redundant requests and their operating cost."),
    ("DISTRIBUTION", "20%", "Simpler SDK adoption",
     "Led the move from CocoaPods to Swift Package Manager across native iOS, Flutter and React Native."),
    ("CROSS-PLATFORM", "7+", "Hybrid plugins",
     "Flutter, React Native, Expo and Cordova plugins on top of the native SDKs."),
    ("AI TOOLING", "1-click", "AI-guided SDK integration",
     "Agentic skills that integrate the SDK for clients, plus a chat assistant that explains SDK activity."),
]

# WebEngage SDK contributions: platform, commits on public branches, repo count.
SDK_ROWS = [
    ("iOS", 154, 4),
    ("Flutter", 29, 3),
    ("React Native · Expo", 15, 4),
    ("Cordova · Unity", 10, 2),
]
SDK_TOTAL_LABEL = "200+ commits"
SDK_SUBTITLE = "across 13 public WebEngage SDK repositories"


def text_w(s, size, mono=False, bold=False, spacing=0):
    """Rough rendered width of a string, for layout only."""
    return len(s) * (size * (0.6 if mono else 0.64 if bold else 0.56) + spacing)


def caps(s):
    """Uppercase for mono labels, keeping the platform name as 'iOS'."""
    return re.sub(r"IOS", "iOS", s.upper())


def typed_line(x, y, size, text, char_w):
    """Monospace line that types itself once, then leaves a blinking cursor.

    The base state is fully visible, so renderers without SMIL support show the whole line."""
    full = (len(text) + 2) * char_w
    return f"""<clipPath id="typeclip"><rect x="{x}" y="{y - size}" width="{full}" height="{size * 1.6}">
    <animate attributeName="width" values="0;{full}" dur="2.2s" begin="0.3s" fill="freeze"/>
  </rect></clipPath>
  <g clip-path="url(#typeclip)">
    <text x="{x}" y="{y}" class="mono" font-size="{size}"><tspan fill="{LIME}">&gt; </tspan><tspan fill="{TEXT}">{esc(text)}</tspan></text>
  </g>
  <rect x="{x + full + 4}" y="{y - size * 0.8}" width="{size * 0.5}" height="{size}" fill="{LIME}">
    <animate attributeName="x" values="{x + 4};{x + full + 4}" dur="2.2s" begin="0.3s" fill="freeze"/>
    <animate attributeName="opacity" values="1;0;1" dur="1.1s" begin="2.5s" repeatCount="indefinite" calcMode="discrete"/>
  </rect>"""


def live_dot(cx, cy, r):
    """A lime 'available' dot with a soft pulse."""
    return f"""<circle cx="{cx}" cy="{cy}" r="{r * 2.2}" fill="{LIME}" opacity="0.18">
    <animate attributeName="r" values="{r};{r * 2.6};{r}" dur="2.4s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.35;0;0.35" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{LIME}"/>"""


def stack_layer(x, y, w, label, text, stroke):
    return f"""<rect x="{x}" y="{y}" width="{w}" height="66" rx="12" fill="{SURFACE}" fill-opacity="0.88" stroke="{stroke}" stroke-opacity="0.75"/>
  <text x="{x + 20}" y="{y + 26}" class="mono" font-size="11.5" fill="{DIM}" letter-spacing="1.5">{esc(label)}</text>
  <text x="{x + 20}" y="{y + 49}" class="sans" font-size="15" fill="{TEXT}">{esc(text)}</text>"""


# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------
def hero():
    w, h = 1280, 400
    defs, bg = panel(w, h, rx=20)
    lx, lw = 836, 384
    layers = [
        ("CROSS-PLATFORM", "Flutter · React Native · Expo · Cordova", CYAN),
        ("PLUGIN BRIDGE", "Method channels · Native modules · Plugins", MINT),
        ("NATIVE iOS SDK", "Swift · Objective-C · App extensions", LIME),
    ]
    ys = [86, 170, 254]
    stack = "\n  ".join(stack_layer(lx, y, lw, l, t, c) for (l, t, c), y in zip(layers, ys))
    connectors = ""
    for y in (152, 236):
        cx = lx + lw / 2
        connectors += f"""<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y + 18}" stroke="{BORDER}" stroke-width="2" stroke-dasharray="3 3"/>
  <circle cx="{cx}" cy="{y + 18}" r="3" fill="{LIME}"><animate attributeName="cy" values="{y + 18};{y}" dur="1.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;0" dur="1.6s" repeatCount="indefinite"/></circle>
  """
    body = f"""{defs}
{bg}
<g>
  {live_dot(79, 93, 5)}
  <text x="96" y="98" class="mono" font-size="15" fill="{CYAN}" letter-spacing="2">{esc(KICKER)}</text>
  <text x="68" y="182" class="sans" font-size="78" font-weight="800" fill="{TEXT}" letter-spacing="-2.5">{esc(NAME)}</text>
  <text x="72" y="232" class="sans" font-size="30" font-weight="650" fill="url(#accent)">{esc(TAGLINE)}</text>
  {typed_line(72, 296, 19, TYPED, 11.45)}
  <text x="72" y="350" class="mono" font-size="13.5" fill="{MUTED}">{esc(PLATFORMS)}</text>
</g>
<g>
  {stack}
  {connectors}
</g>
<rect x="0" y="{h - 3}" width="{w}" height="3" fill="url(#accent)" opacity="0.9"/>"""
    write_svg("hero.svg", body, w, h, f"{NAME}: {TAGLINE}. iOS engineer, open to new roles.")


def hero_mobile():
    w, h = 720, 560
    defs, bg = panel(w, h, rx=24)
    body = f"""{defs}
{bg}
<text x="48" y="92" class="mono" font-size="19" fill="{CYAN}" letter-spacing="2">iOS ENGINEER</text>
{live_dot(55, 117, 6)}
<text x="74" y="124" class="mono" font-size="19" fill="{LIME}" letter-spacing="2">OPEN TO NEW ROLES</text>
<text x="44" y="226" class="sans" font-size="76" font-weight="800" fill="{TEXT}" letter-spacing="-2.5">{esc(NAME)}</text>
<text x="48" y="290" class="sans" font-size="38" font-weight="650" fill="url(#accent)">iOS SDK &amp; Mobile</text>
<text x="48" y="338" class="sans" font-size="38" font-weight="650" fill="url(#accent)">Platform Engineering</text>
{typed_line(48, 418, 22, "iOS SDKs · dev tools · AI agents", 13.25)}
<text x="48" y="484" class="mono" font-size="18" fill="{MUTED}">iOS · Swift · Obj-C · Flutter · RN</text>
<rect x="0" y="{h - 4}" width="{w}" height="4" fill="url(#accent)" opacity="0.9"/>"""
    write_svg("hero-mobile.svg", body, w, h, f"{NAME}: {TAGLINE}. iOS engineer, open to new roles.")


# ---------------------------------------------------------------------------
# Metrics strip
# ---------------------------------------------------------------------------
def metric_cell(cx, y, num, label, num_size, label_size):
    return f"""<text x="{cx}" y="{y}" text-anchor="middle" class="sans" font-size="{num_size}" font-weight="800" fill="url(#accent)">{esc(num)}</text>
  <text x="{cx}" y="{y + label_size * 2.1}" text-anchor="middle" class="mono" font-size="{label_size}" fill="{MUTED}" letter-spacing="1">{esc(caps(label))}</text>"""


def metrics():
    w, h = 1280, 140
    defs = f"<defs>{ACCENT_GRADIENT}</defs>"
    cw = w / len(METRICS)
    cells = []
    for i, (n, l) in enumerate(METRICS):
        if i:
            cells.append(f'<line x1="{i * cw}" y1="34" x2="{i * cw}" y2="{h - 34}" stroke="{BORDER}"/>')
        cells.append(metric_cell(i * cw + cw / 2, 74, n, l, 44, 13))
    body = f"""{defs}
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.5"/>
{chr(10).join(cells)}"""
    write_svg("metrics.svg", body, w, h, " · ".join(f"{n} {l}" for n, l in METRICS))


def metrics_mobile():
    w, h = 720, 320
    defs = f"<defs>{ACCENT_GRADIENT}</defs>"
    cells = [f'<line x1="{w / 2}" y1="36" x2="{w / 2}" y2="{h - 36}" stroke="{BORDER}"/>',
             f'<line x1="36" y1="{h / 2}" x2="{w - 36}" y2="{h / 2}" stroke="{BORDER}"/>']
    for i, (n, l) in enumerate(METRICS):
        cx = w / 4 + (i % 2) * w / 2
        cy = 88 + (i // 2) * h / 2
        cells.append(metric_cell(cx, cy, n, l, 56, 17))
    body = f"""{defs}
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.5"/>
{chr(10).join(cells)}"""
    write_svg("metrics-mobile.svg", body, w, h, " · ".join(f"{n} {l}" for n, l in METRICS))


# ---------------------------------------------------------------------------
# Section headers
# ---------------------------------------------------------------------------
# The title is light on GitHub's dark theme; this flips it to navy when the viewer's system is light.
LIGHT_TITLE = f"@media (prefers-color-scheme: light) {{ .title {{ fill: {BG}; }} }}"


def section(slug, num, title):
    grad = f"""<defs>
  <linearGradient id="line" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{LIME}" stop-opacity="0.95"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
  </linearGradient>
</defs>"""
    w, h, tx = 720, 56, 58
    line_x = tx + len(title) * 12.2 + 24
    body = f"""{grad}
<rect x="0" y="14" width="44" height="28" rx="8" fill="{SURFACE}" stroke="{BORDER}"/>
<text x="22" y="33" text-anchor="middle" class="mono" font-size="13" font-weight="600" fill="{LIME}">{num}</text>
<text x="{tx}" y="36.5" class="sans title" font-size="22" font-weight="700" fill="{TEXT}">{esc(title)}</text>
<rect x="{line_x}" y="27.5" width="{w - line_x}" height="1.5" fill="url(#line)"/>"""
    write_svg(f"section-{slug}.svg", body, w, h, f"{num} {title}", LIGHT_TITLE)

    # Phone variant: narrower viewBox so the title stays ~20px on a 390px screen.
    w, h, tx = 380, 48, 50
    line_x = tx + len(title) * 10.6 + 16
    body = f"""{grad}
<rect x="0" y="10" width="38" height="28" rx="8" fill="{SURFACE}" stroke="{BORDER}"/>
<text x="19" y="29" text-anchor="middle" class="mono" font-size="12" font-weight="600" fill="{LIME}">{num}</text>
<text x="{tx}" y="31" class="sans title" font-size="19" font-weight="700" fill="{TEXT}">{esc(title)}</text>
""" + (f'<rect x="{line_x}" y="23.5" width="{w - line_x}" height="1.5" fill="url(#line)"/>' if line_x < w - 20 else "")
    write_svg(f"section-{slug}-mobile.svg", body, w, h, f"{num} {title}", LIGHT_TITLE)


# ---------------------------------------------------------------------------
# Experience timeline
# ---------------------------------------------------------------------------
def timeline():
    w, h = 1280, 240
    x0, x1, y0, y1 = 80, 1200, 2018.75, 2027.25
    sx = lambda yr: x0 + (yr - y0) / (y1 - y0) * (x1 - x0)
    parts = [f'<rect x="{x0}" y="118" width="{x1 - x0}" height="4" rx="2" fill="{SURFACE}"/>']
    for yr in range(2019, 2028):
        x = sx(yr)
        parts.append(f'<line x1="{x}" y1="112" x2="{x}" y2="128" stroke="{BORDER}"/>'
                     f'<text x="{x}" y="152" text-anchor="middle" class="mono" font-size="14" fill="{DIM}">{yr}</text>')
    last = len(ROLES) - 1
    for i, (company, role, s, e, dates, col) in enumerate(ROLES):
        xs, xe = sx(s), sx(e)
        fill = "url(#accent)" if i == last else col
        parts.append(f'<rect x="{xs + 2}" y="116" width="{max(4, xe - xs - 4)}" height="8" rx="4" fill="{fill}"/>')
        parts.append(f'<circle cx="{xs + 2}" cy="120" r="6" fill="{BG}" stroke="{LIME if i == last else col}" stroke-width="2.5"/>')
        mid = (xs + xe) / 2
        short = (xe - xs) < 60          # a short stint: drop its dates a line lower so they don't collide
        date_y = 212 if short else 188
        date_col = col
        parts.append(f'<text x="{mid}" y="70" text-anchor="middle" class="sans" font-size="23" font-weight="700" fill="{TEXT}">{esc(company)}</text>'
                     f'<text x="{mid}" y="98" text-anchor="middle" class="sans" font-size="17" fill="{MUTED}">{esc(role)}</text>'
                     f'<text x="{mid}" y="{date_y}" text-anchor="middle" class="mono" font-size="15" fill="{date_col}">{esc(dates)}</text>')
    nx = sx(NOW)
    parts.append(live_dot(nx, 120, 7))
    parts.append(f'<text x="{nx}" y="70" text-anchor="middle" class="sans" font-size="23" font-weight="700" fill="{TEXT}">Now</text>'
                 f'<text x="{nx - 6}" y="98" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{LIME}">Open to new roles</text>'
                 f'<text x="{nx}" y="188" text-anchor="middle" class="mono" font-size="15" fill="{LIME}">{NOW_LABEL}</text>')
    body = f"""<defs>{ACCENT_GRADIENT}</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
{chr(10).join(parts)}"""
    write_svg("timeline.svg", body, w, h, "Experience timeline: " + "; ".join(f"{c}, {r}, {d}" for c, r, _, _, d, _ in ROLES)
              + "; now open to new roles")


def timeline_mobile():
    items = [("Open to new roles", "iOS Engineer", "Now", LIME, True)]
    items += [(c, r, d, col, False) for c, r, _, _, d, col in reversed(ROLES)]
    step, top = 132, 70
    w, h = 720, top + step * len(items) - 18
    parts = [f'<line x1="64" y1="{top}" x2="64" y2="{top + step * (len(items) - 1)}" stroke="{BORDER}" stroke-width="3"/>']
    for i, (title, role, dates, col, live) in enumerate(items):
        y = top + i * step
        if live:
            parts.append(live_dot(64, y, 10))
        else:
            parts.append(f'<circle cx="64" cy="{y}" r="11" fill="{BG}" stroke="{col}" stroke-width="4"/>')
        parts.append(f'<text x="104" y="{y + 10}" class="sans" font-size="32" font-weight="700" fill="{LIME if live else TEXT}">{esc(title)}</text>'
                     f'<text x="104" y="{y + 46}" class="sans" font-size="22" fill="{MUTED}">{esc(role)}</text>'
                     f'<text x="104" y="{y + 78}" class="mono" font-size="19" fill="{col}">{esc(dates)}</text>')
    body = f"""<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
{chr(10).join(parts)}"""
    write_svg("timeline-mobile.svg", body, w, h, "Experience timeline: now open to new roles; "
              + "; ".join(f"{c}, {r}, {d}" for c, r, _, _, d, _ in reversed(ROLES)))


# ---------------------------------------------------------------------------
# Intro: Swift "Profile.swift" editor card
# ---------------------------------------------------------------------------
SWIFT_DESKTOP = [
    'struct Shubham: Engineer {',
    '    let role       = "iOS Engineer"                    // open to new roles',
    '    let lastRole   = "Software Engineer @ WebEngage"   // Nov 2022 – Oct 2026',
    '    let core       = Platform.iOS                      // since Feb 2019',
    '    let experience = 7.years                           // Swift & Objective-C',
    '    let platforms  = ["iOS", "Flutter", "React Native", "Expo", "Cordova"]',
    '    let focus      = ["iOS SDKs", "Push & In-App messaging",',
    '                      "Developer tools", "AI agents"]',
    '}',
]
SWIFT_MOBILE = [
    'struct Shubham: Engineer {',
    '  let role = "iOS Engineer"',
    '  let status = "Open to new roles"',
    '  let core = Platform.iOS // 2019',
    '  let experience = 7.years',
    '  let platforms = [',
    '    "iOS", "Flutter",',
    '    "React Native", "Expo"]',
    '  let focus = [',
    '    "iOS SDKs", "Push & In-App",',
    '    "Dev tools", "AI agents"]',
    '}',
]
# Xcode-style highlighting with the LiftDays muscle colors.
_SWIFT = re.compile(r'(//.*$)|("[^"]*")|\b(struct|let|var|func|extension|protocol)\b|\b(\d+)\b'
                    r'|\b(Shubham|Engineer|Platform)\b|(\.(?:years|iOS))')
_SWIFT_COLORS = [DIM, ORANGE, PINK, YELLOW, CYAN, TEAL]


def swift_line(line):
    out, pos = [], 0
    for m in _SWIFT.finditer(line):
        if m.start() > pos:
            out.append((line[pos:m.start()], TEXT))
        group = [i for i in range(1, 7) if m.group(i)][0]
        out.append((m.group(0), _SWIFT_COLORS[group - 1]))
        pos = m.end()
    out.append((line[pos:], TEXT))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in out if t)


def intro_card(name, lines, w, size, lh, pad):
    bar = 46
    h = bar + pad + len(lines) * lh + pad - lh * 0.35
    rows = "\n".join(
        f'<text x="{pad + 34}" y="{bar + pad + i * lh}" class="mono" font-size="{size - 3}" fill="{DIM}" text-anchor="end">{i + 1}</text>'
        f'<text x="{pad + 56}" y="{bar + pad + i * lh}" class="mono" font-size="{size}" xml:space="preserve">{swift_line(l)}</text>'
        for i, l in enumerate(lines))
    tab = "Profile.swift"
    body = f"""<defs><radialGradient id="g" cx="1" cy="0" r="0.8"><stop offset="0" stop-color="{LIME}" stop-opacity="0.10"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#g)"/>
<rect width="{w}" height="{bar}" fill="{SURFACE}"/><line x1="0" y1="{bar}" x2="{w}" y2="{bar}" stroke="{BORDER}"/></g>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" stroke="{BORDER}" stroke-width="1.5"/>
<circle cx="26" cy="23" r="6" fill="#FF5F57"/><circle cx="46" cy="23" r="6" fill="#FEBC2E"/><circle cx="66" cy="23" r="6" fill="#28C840"/>
<rect x="92" y="10" width="{len(tab) * 9 + 52}" height="36" rx="8" fill="{BG}"/>
<rect x="106" y="21" width="14" height="14" rx="4" fill="{ORANGE}"/>
<text x="128" y="33" class="mono" font-size="14" fill="{TEXT}">{tab}</text>
{rows}"""
    write_svg(name, body, w, round(h), "Profile.swift: " + " ".join(l.strip() for l in lines))


# ---------------------------------------------------------------------------
# Impact cards
# ---------------------------------------------------------------------------
def impact(name, w, cols, pad, gap, card_h, num_size, title_size, desc_size, wrap_chars):
    rows = (len(IMPACT) + cols - 1) // cols
    cw = (w - 2 * pad - (cols - 1) * gap) / cols
    h = pad + rows * card_h + (rows - 1) * gap + pad
    cards = []
    for i, (kicker, metric, title, desc) in enumerate(IMPACT):
        x = pad + (i % cols) * (cw + gap)
        y = pad + (i // cols) * (card_h + gap)
        lines = textwrap.wrap(desc, wrap_chars)
        kicker_size = desc_size - 2.5
        desc_svg = "".join(
            f'<text x="{x + 24}" y="{y + 64 + num_size + title_size + 20 + j * desc_size * 1.45}" class="sans" '
            f'font-size="{desc_size}" fill="{MUTED}">{esc(t)}</text>' for j, t in enumerate(lines))
        cards.append(
            f'<rect x="{x}" y="{y}" width="{cw}" height="{card_h}" rx="14" fill="{SURFACE}" fill-opacity="0.92" stroke="{BORDER}"/>'
            f'<rect x="{x}" y="{y + 18}" width="3" height="{kicker_size + 8}" rx="1.5" fill="{LIME}"/>'
            f'<text x="{x + 24}" y="{y + 30}" class="mono" font-size="{kicker_size}" fill="{CYAN}" letter-spacing="1.5">{esc(kicker)}</text>'
            f'<text x="{x + 22}" y="{y + 44 + num_size}" class="sans" font-size="{num_size}" font-weight="800" fill="url(#accent)" letter-spacing="-1">{esc(metric)}</text>'
            f'<text x="{x + 24}" y="{y + 52 + num_size + title_size}" class="sans" font-size="{title_size}" font-weight="700" fill="{TEXT}">{esc(title)}</text>'
            + desc_svg)
    defs, bg = panel(w, h, rx=18, clip_id="impactframe")
    body = f"""{defs}
{bg}
{chr(10).join(cards)}"""
    write_svg(name, body, w, round(h), "Impact: " + "; ".join(f"{m} {t}" for _, m, t, _ in IMPACT))


# ---------------------------------------------------------------------------
# WebEngage SDK contributions chart
# ---------------------------------------------------------------------------
def sdk_chart(name, w, label_size, num_size, row_h, label_w, mobile=False):
    pad, top = 40, 92
    h = top + len(SDK_ROWS) * row_h + 34
    mx = max(c for _, c, _ in SDK_ROWS)
    rows = []
    for i, (plat, commits, repos) in enumerate(SDK_ROWS):
        y = top + i * row_h
        if mobile:
            ty, by, bx, bw = y, y + 22, pad, w - 2 * pad
        else:
            ty, by, bx, bw = y + 22, y + 8, pad + label_w, w - 2 * pad - label_w - 110
        rows.append(f'<text x="{pad}" y="{ty}" class="sans" font-size="{label_size}" font-weight="600" fill="{TEXT}">{esc(plat)}</text>')
        rows.append(f'<text x="{w - pad}" y="{ty}" text-anchor="end" class="mono" font-size="{label_size - 3}" fill="{DIM}">{repos} repos</text>')
        rows.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="14" rx="7" fill="{SURFACE}"/>')
        fw = max(14, bw * commits / mx)
        inside = fw > bw - 70
        rows.append(f'<rect x="{bx}" y="{by}" width="{fw}" height="14" rx="7" fill="url(#accent)"/>')
        rows.append(f'<text x="{bx + fw - 10 if inside else bx + fw + 10}" y="{by + 12}" '
                    f'text-anchor="{"end" if inside else "start"}" class="mono" font-size="{num_size}" font-weight="700" '
                    f'fill="{BG if inside else TEXT}">{commits}</text>')
    head_size = label_size + 10
    sub_x = pad + text_w(SDK_TOTAL_LABEL, head_size, bold=True) + 18
    body = f"""<defs>{ACCENT_GRADIENT}</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
<text x="{pad}" y="54" class="sans" font-size="{head_size}" font-weight="800" fill="url(#accent)">{esc(SDK_TOTAL_LABEL)}</text>
<text x="{sub_x}" y="54" class="sans" font-size="{label_size + 1}" fill="{MUTED}">{"" if mobile else esc(SDK_SUBTITLE)}</text>
{chr(10).join(rows)}"""
    write_svg(name, body, w, h, f"{SDK_TOTAL_LABEL} {SDK_SUBTITLE}: "
              + "; ".join(f"{p} {c} ({r} repos)" for p, c, r in SDK_ROWS))


# ---------------------------------------------------------------------------
# Contact footer banner
# ---------------------------------------------------------------------------
def contact_footer(name, w, h, title_size, sub_size, lines, sub):
    defs, bg = panel(w, h, rx=20)
    cy = h / 2 - (len(lines) - 1) * title_size * 0.6
    titles = "".join(
        f'<text x="{w / 2}" y="{cy + i * title_size * 1.15}" text-anchor="middle" class="sans" font-size="{title_size}" '
        f'font-weight="800" letter-spacing="-1.5" fill="{"url(#accent)" if i == len(lines) - 1 else TEXT}">{esc(t)}</text>'
        for i, t in enumerate(lines))
    sub_y = cy + len(lines) * title_size * 1.15 + sub_size * 0.6
    kicker = f"{NAME.upper()} · {LOCATION}"
    kx = w / 2 + 8 - text_w(kicker, sub_size - 2, mono=True, spacing=2) / 2 - 16
    body = f"""{defs}
{bg}
{live_dot(kx, cy - title_size * 1.25 - (sub_size - 2) * 0.35, 5)}
<text x="{w / 2 + 8}" y="{cy - title_size * 1.25}" text-anchor="middle" class="mono" font-size="{sub_size - 2}" fill="{CYAN}" letter-spacing="2">{esc(kicker)}</text>
{titles}
<text x="{w / 2}" y="{sub_y}" text-anchor="middle" class="sans" font-size="{sub_size}" fill="{MUTED}">{esc(sub)}</text>
<rect x="0" y="{h - 3}" width="{w}" height="3" fill="url(#accent)" opacity="0.9"/>"""
    write_svg(name, body, w, h, "Contact: " + " ".join(lines))


if __name__ == "__main__":
    hero()
    hero_mobile()
    metrics()
    metrics_mobile()
    for s in SECTIONS:
        section(*s)
    timeline()
    timeline_mobile()
    intro_card("intro.svg", SWIFT_DESKTOP, 1280, 19, 34, 36)
    intro_card("intro-mobile.svg", SWIFT_MOBILE, 720, 24, 40, 30)
    impact("impact.svg", 1280, 3, 28, 20, 236, 46, 19, 15, 46)
    impact("impact-mobile.svg", 720, 2, 24, 16, 300, 48, 21, 17, 30)
    sdk_chart("sdk.svg", 1280, 19, 15, 58, 330)
    sdk_chart("sdk-mobile.svg", 720, 24, 18, 82, 0, mobile=True)
    contact_footer("contact.svg", 1280, 300, 58, 19, ["Hiring an iOS engineer?", "Let's talk."],
                   "iOS SDKs · Push & in-app messaging · Developer tools · AI agents")
    contact_footer("contact-mobile.svg", 720, 440, 58, 22, ["Hiring an iOS", "engineer?", "Let's talk."],
                   "iOS SDKs · Developer tools · AI agents")
