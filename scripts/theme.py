"""Shared design tokens and SVG helpers for the profile README assets.

Colors come from the "Midnight Neon" theme of LiftDays:
https://github.com/ShubhamNaidu/LiftDays/blob/main/LiftDays/Theme/AppTheme.swift
"""
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

# Midnight Neon (AppTheme.swift)
BG = "#0B1020"         # background: deep navy
BG_LOW = "#121B38"     # splashBottom
SURFACE = "#161E36"    # surface: cards and cells
SURFACE_2 = "#212B4A"  # surfaceSecondary: raised
BORDER = "#2A3760"     # border and divider
LIME = "#C7F000"       # accent: neon lime
CYAN = "#3DE0FF"       # accentSecondary: electric cyan
ON_ACCENT = "#0B1020"  # onAccent
TEXT = "#EEF2FF"       # primaryText
MUTED = "#8E9AC0"      # secondaryText
DIM = "#6B78A3"        # tertiary text, between secondaryText and border
MINT = "#82E880"       # midpoint of the lime-to-cyan gradient

# Muscle-group colors (LiftDays/Models/Muscle.swift, dark variants), used for code syntax.
PINK = "#FF7AB6"       # cardio
ORANGE = "#FFA24C"     # biceps
YELLOW = "#FFD54F"     # core
TEAL = "#4DD0C1"       # shoulders

SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, Roboto, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"

STYLE = f"""<style>
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
</style>"""

ACCENT_GRADIENT = f"""<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{LIME}"/><stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>"""


def write_svg(name, body, w, h, title=None, extra_style=""):
    t = f"<title>{escape(title)}</title>\n" if title else ""
    style = STYLE if not extra_style else STYLE.replace("</style>", extra_style + "\n</style>")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'fill="none" role="img">\n{t}{style}\n{body}\n</svg>\n')
    path = os.path.join(ASSETS, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", os.path.relpath(path, ROOT))


def panel(w, h, rx=18, glow=True, clip_id="frame"):
    """Background panel: navy with a faint grid, a lime glow top-left and a cyan glow bottom-right
    (the LiftDays splash screen)."""
    glows = ""
    if glow:
        glows = f"""
  <rect width="{w}" height="{h}" fill="url(#glowL)"/>
  <rect width="{w}" height="{h}" fill="url(#glowC)"/>"""
    defs = f"""<defs>
  {ACCENT_GRADIENT}
  <linearGradient id="depth" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG_LOW}"/>
  </linearGradient>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
    <path d="M40 0H0V40" stroke="#FFFFFF" stroke-opacity="0.035"/>
  </pattern>
  <radialGradient id="glowL" cx="0.08" cy="0" r="0.75">
    <stop offset="0" stop-color="{LIME}" stop-opacity="0.16"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowC" cx="1" cy="1" r="0.7">
    <stop offset="0" stop-color="{CYAN}" stop-opacity="0.12"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="{clip_id}"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{rx}"/></clipPath>
</defs>"""
    bg = f"""<g clip-path="url(#{clip_id})">
  <rect width="{w}" height="{h}" fill="url(#depth)"/>
  <rect width="{w}" height="{h}" fill="url(#grid)"/>{glows}
</g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{rx}" stroke="{BORDER}" stroke-width="1.5"/>"""
    return defs, bg
