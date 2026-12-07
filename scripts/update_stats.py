#!/usr/bin/env python3
"""Builds the GitHub activity cards from GitHub's public contribution calendars.

Fetches the calendars of both accounts (personal + work), keeps every day with contributions in
data/contributions.json, and renders:
  assets/activity.svg         one row per year, one cell per week (desktop)
  assets/activity-mobile.svg  one row per year, one cell per month (phones)

    python3 scripts/update_stats.py            # refresh this year (and last year in early January)
    python3 scripts/update_stats.py --full     # refetch every year
    python3 scripts/update_stats.py --offline  # only rebuild the SVGs from data/contributions.json

Run daily by .github/workflows/update-stats.yml. Standard library only; needs no token.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser
from xml.sax.saxutils import escape as esc

from theme import ACCENT_GRADIENT, BG, CYAN, DIM, LIME, MUTED, ROOT, SURFACE, TEXT, write_svg

ACCOUNTS = [  # (username, first year with activity)
    ("ShubhamNaidu", 2018),   # personal
    ("ShubhamN123", 2022),    # work (WebEngage)
]
ACCOUNTS_LABEL = "ShubhamNaidu + ShubhamN123 (work)"
YEARS_SHOWN = 4               # rows on the cards: the most recent years
DATA = os.path.join(ROOT, "data", "contributions.json")
LEVEL_COLORS = [SURFACE, "#34461E", "#62801A", LIME, CYAN]
MONTHS = "JFMAMJJASOND"


class CalendarParser(HTMLParser):
    """Collects day cells (id -> date) and their tooltips (id -> text) from the calendar fragment."""

    def __init__(self):
        super().__init__()
        self.id_to_date, self.tips = {}, {}
        self._tip_for, self._buf = None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and a.get("data-date") and a.get("id"):
            self.id_to_date[a["id"]] = a["data-date"]
        elif tag == "tool-tip" and a.get("for"):
            self._tip_for, self._buf = a["for"], []

    def handle_data(self, data):
        if self._tip_for is not None:
            self._buf.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self._tip_for is not None:
            self.tips[self._tip_for] = "".join(self._buf).strip()
            self._tip_for = None


def fetch_year(user, year):
    """Days with contributions in one calendar year, as {"YYYY-MM-DD": count}."""
    url = f"https://github.com/users/{user}/contributions?from={year}-01-01&to={year}-12-31"
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-stats"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    p = CalendarParser()
    p.feed(html)
    counts = {}
    for cell_id, day in p.id_to_date.items():
        if day.startswith(f"{year}-"):
            m = re.match(r"(\d+)", p.tips.get(cell_id, "").replace(",", ""))
            counts[day] = int(m.group(1)) if m else 0  # "No contributions on ..." -> 0
    if len(counts) < 360:
        raise RuntimeError(f"calendar for {user} {year} has only {len(counts)} days")
    return {d: n for d, n in sorted(counts.items()) if n}


def load():
    if os.path.exists(DATA):
        with open(DATA, encoding="utf-8") as f:
            return json.load(f)
    return {"accounts": {}}


def save(data):
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote", os.path.relpath(DATA, ROOT))


def refresh(data, today, full):
    changed = False
    for user, first in ACCOUNTS:
        years = data["accounts"].setdefault(user, {})
        for year in range(first, today.year + 1):
            key = str(year)
            stale = full or key not in years or year == today.year or (year == today.year - 1 and today.timetuple().tm_yday <= 7)
            if not stale:
                continue
            try:
                years[key] = fetch_year(user, year)
                changed = True
                print(f"fetched {user} {year}: {sum(years[key].values())} contributions")
            except Exception as e:  # keep the last good data; the card still renders
                print(f"warning: {user} {year}: {e}", file=sys.stderr)
            time.sleep(1)
    if changed:
        data["updated"] = today.isoformat()
    return changed


def daily_totals(data):
    total = {}
    for years in data["accounts"].values():
        for days in years.values():
            for day, n in days.items():
                total[day] = total.get(day, 0) + n
    return total


def summary(days, today):
    by_year = {}
    for d, n in days.items():
        by_year[d[:4]] = by_year.get(d[:4], 0) + n
    busiest = max(by_year.items(), key=lambda kv: kv[1]) if by_year else ("—", 0)
    since = (today - dt.timedelta(days=365)).isoformat()
    last12 = sum(n for d, n in days.items() if since < d <= today.isoformat())
    return [
        (f"{sum(days.values()):,}", "Contributions"),
        (f"{sum(1 for n in days.values() if n):,}", "Active days"),
        (busiest[0], f"Busiest year · {busiest[1]:,}"),
        (f"{last12:,}", "Last 12 months"),
    ], by_year


def level(n, cuts):
    return 0 if n == 0 else 1 + sum(n > c for c in cuts)


def cuts_for(values):
    nz = sorted(v for v in values if v)
    return [nz[int(len(nz) * q)] for q in (0.25, 0.5, 0.75)] if nz else [1, 2, 3]


def stats_block(stats, w, pad, cols, num_size, label_size, top=64):
    cw = (w - 2 * pad) / cols
    row_h = num_size + label_size + 30
    out = []
    for i, (num, label) in enumerate(stats):
        cx = pad + cw * (i % cols)
        y = top + (i // cols) * row_h + num_size * 0.8
        out.append(f'<text x="{cx}" y="{y}" class="sans" font-size="{num_size}" font-weight="800" fill="url(#accent)">{esc(num)}</text>'
                   f'<text x="{cx}" y="{y + label_size + 12}" class="mono" font-size="{label_size}" fill="{MUTED}" letter-spacing="1">{esc(label.upper())}</text>')
    rows = (len(stats) + cols - 1) // cols
    return "".join(out), top + rows * row_h


def legend(x_right, y, size, label_size):
    step = size + 4
    lx = x_right - 5 * step - 40
    return (f'<text x="{lx - 8}" y="{y}" text-anchor="end" class="mono" font-size="{label_size}" fill="{DIM}">Less</text>'
            + "".join(f'<rect x="{lx + i * step}" y="{y - size + 2}" width="{size}" height="{size}" rx="3" fill="{c}"/>'
                      for i, c in enumerate(LEVEL_COLORS))
            + f'<text x="{lx + 5 * step + 4}" y="{y}" class="mono" font-size="{label_size}" fill="{DIM}">More</text>')


def card(name, w, h, caption, label_size, inner, title, pad):
    body = f"""<defs>{ACCENT_GRADIENT}</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="{BG}" stroke="#2A3760" stroke-width="1.5"/>
<text x="{pad}" y="44" class="mono" font-size="{label_size + 1}" fill="{CYAN}" letter-spacing="1.5">{esc(caption)}</text>
{inner}"""
    write_svg(name, body, w, h, title)


def weekly_card(days, years, stats, today):
    w, pad, cell, gap, row_gap = 1280, 36, 16, 4, 10
    label_w, total_w = 64, 64
    stats_svg, bottom = stats_block(stats, w, pad, 4, 34, 12)
    grid_top = bottom + 30
    gx = pad + label_w
    weeks = {}
    for d, n in days.items():
        day = dt.date.fromisoformat(d)
        if str(day.year) in years:
            key = (day.year, min(52, (day - dt.date(day.year, 1, 1)).days // 7))
            weeks[key] = weeks.get(key, 0) + n
    cuts = cuts_for(weeks.values())
    parts = []
    for m in range(1, 13):  # month labels, placed on the week that holds the 1st
        col = (dt.date(2023, m, 1) - dt.date(2023, 1, 1)).days // 7
        parts.append(f'<text x="{gx + col * (cell + gap)}" y="{grid_top - 10}" class="mono" font-size="12" fill="{MUTED}">'
                     f'{dt.date(2023, m, 1).strftime("%b")}</text>')
    for r, year in enumerate(years):
        y = grid_top + r * (cell + row_gap)
        y_total = sum(n for d, n in days.items() if d.startswith(year))
        parts.append(f'<text x="{pad}" y="{y + cell - 3}" class="mono" font-size="13" fill="{TEXT if y_total else DIM}">{year}</text>')
        parts.append(f'<text x="{w - pad}" y="{y + cell - 3}" text-anchor="end" class="mono" font-size="13" fill="{MUTED}">{y_total:,}</text>')
        for c in range(53):
            start = dt.date(int(year), 1, 1) + dt.timedelta(days=7 * c)
            if start.year != int(year):
                continue
            x = gx + c * (cell + gap)
            if start > today:  # weeks still to come: outline only
                parts.append(f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{cell - 1}" height="{cell - 1}" rx="3.5" stroke="{SURFACE}"/>')
                continue
            n = weeks.get((int(year), c), 0)
            parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3.5" fill="{LEVEL_COLORS[level(n, cuts)]}">'
                         f'<title>{n} in the week of {start.strftime("%-d %b %Y")}</title></rect>')
    grid_bottom = grid_top + len(years) * (cell + row_gap) - row_gap
    h = grid_bottom + 64
    ly = h - 28
    footer = (f'<text x="{pad}" y="{ly}" class="mono" font-size="12" fill="{DIM}">{esc(ACCOUNTS_LABEL)} · weekly totals · updated {today.isoformat()}</text>'
              + legend(w - pad, ly, 12, 12))
    caption = f"GITHUB ACTIVITY · {years[0]}–{years[-1]}"
    card("activity.svg", w, h, caption, 12, stats_svg + "\n" + "".join(parts) + "\n" + footer,
         f"{caption}: " + " · ".join(f"{n} {l}" for n, l in stats), pad)


def monthly_card(days, years, stats, today):
    w, pad = 720, 30
    label_w = 74
    stats_svg, bottom = stats_block(stats, w, pad, 2, 44, 15)
    grid_top = bottom + 40
    cw = (w - 2 * pad - label_w) / 12
    cell_w, cell_h, row_gap = cw - 6, 40, 8
    months = {}
    for d, n in days.items():
        if d[:4] in years:
            months[d[:7]] = months.get(d[:7], 0) + n
    cuts = cuts_for(months.values())
    gx = pad + label_w
    parts = [f'<text x="{gx + i * cw + cell_w / 2}" y="{grid_top - 12}" text-anchor="middle" class="mono" font-size="15" fill="{MUTED}">{ch}</text>'
             for i, ch in enumerate(MONTHS)]
    for r, year in enumerate(years):
        y = grid_top + r * (cell_h + row_gap)
        parts.append(f'<text x="{pad}" y="{y + cell_h / 2 + 6}" class="mono" font-size="18" fill="{TEXT}">{year}</text>')
        for m in range(12):
            x = gx + m * cw
            key = f"{year}-{m + 1:02d}"
            if dt.date(int(year), m + 1, 1) > today:
                parts.append(f'<rect x="{x + 0.75}" y="{y + 0.75}" width="{cell_w - 1.5}" height="{cell_h - 1.5}" rx="8" stroke="{SURFACE}" stroke-width="1.5"/>')
                continue
            n = months.get(key, 0)
            lv = level(n, cuts)
            parts.append(f'<rect x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" rx="8" fill="{LEVEL_COLORS[lv]}"><title>{n} in {key}</title></rect>')
            if n:
                label = f"{n / 1000:.1f}k" if n >= 1000 else str(n)
                parts.append(f'<text x="{x + cell_w / 2}" y="{y + cell_h / 2 + 5}" text-anchor="middle" class="mono" font-size="14" '
                             f'font-weight="700" fill="{BG if lv >= 3 else TEXT}">{label}</text>')
    grid_bottom = grid_top + len(years) * (cell_h + row_gap) - row_gap
    h = grid_bottom + 92
    footer = (f'<text x="{pad}" y="{h - 58}" class="mono" font-size="14" fill="{DIM}">{esc(ACCOUNTS_LABEL)}</text>'
              f'<text x="{pad}" y="{h - 32}" class="mono" font-size="14" fill="{DIM}">monthly totals · updated {today.isoformat()}</text>'
              + legend(w - pad, h - 32, 16, 14))
    caption = f"GITHUB ACTIVITY · {years[0]}–{years[-1]}"
    card("activity-mobile.svg", w, h, caption, 15, stats_svg + "\n" + "".join(parts) + "\n" + footer,
         f"{caption}: " + " · ".join(f"{n} {l}" for n, l in stats), pad)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="refetch every year")
    ap.add_argument("--offline", action="store_true", help="skip fetching; rebuild from data/contributions.json")
    args = ap.parse_args()
    today = dt.date.today()
    data = load()
    if not args.offline and refresh(data, today, args.full):
        save(data)
    days = daily_totals(data)
    if not days:
        raise SystemExit("No contribution data yet; run without --offline first.")
    years = [str(y) for y in range(today.year - YEARS_SHOWN + 1, today.year + 1)]
    stats, _ = summary(days, today)
    weekly_card(days, years, stats, today)
    monthly_card(days, years, stats, today)


if __name__ == "__main__":
    main()
