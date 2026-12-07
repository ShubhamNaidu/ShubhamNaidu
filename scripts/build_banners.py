#!/usr/bin/env python3
"""Builds the project banners in assets/screens/ from each app's own store screenshots.

    python3 scripts/build_banners.py --liftdays ../LiftDays --gardenguide ../GardenGuide

Needs Pillow (pip install pillow). The paths point at local clones of the two app repositories.
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from theme import BG, BG_LOW, BORDER, CYAN, LIME, MUTED, ROOT, SURFACE, TEXT

W, H = 1280, 600  # desktop banner; the phone variant is 720 wide

FONT_CANDIDATES = {
    "bold": ["/System/Library/Fonts/SFNS.ttf", "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "medium": ["/System/Library/Fonts/SFNS.ttf", "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "mono": ["/System/Library/Fonts/SFNSMono.ttf", "/System/Library/Fonts/Menlo.ttc",
             "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"],
}

PROJECTS = {
    "liftdays": {
        "name": "LiftDays",
        "kicker": "iPHONE APP · OPEN SOURCE",
        "tagline": "A workout log for iPhone, built around a calendar.",
        "chips": ["Swift", "UIKit", "Core Data", "Swift Charts", "No dependencies"],
        "screens": ["store-1-calendar.png", "store-2-log.png", "store-5-progress.png"],
        "out": "liftdays-banner.jpg",
    },
    "gardenguide": {
        "name": "Garden Guide",
        "kicker": "FLUTTER APP · AI LEARNING PROJECT",
        "tagline": "Plant care for beginners, with an AI that can look at your plants.",
        "chips": ["Flutter", "FastAPI", "Gemini", "Tool-calling agent", "iOS + Android"],
        "screens": ["store-2-photo-check.png", "store-3-garden-buddy.png", "store-1-today.png"],
        "out": "gardenguide-banner.jpg",
    },
}


def font(kind, size):
    for path in FONT_CANDIDATES[kind]:
        if os.path.exists(path):
            f = ImageFont.truetype(path, size)
            if path.endswith("SFNS.ttf"):  # variable font: pick a weight
                try:
                    f.set_variation_by_name("Heavy" if kind == "bold" else "Medium")
                except Exception:
                    pass
            return f
    return ImageFont.load_default(size)


def rgb(hex_color, alpha=255):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def glow(size, color, alpha):
    """A soft radial glow as an RGBA layer."""
    mask = Image.radial_gradient("L").resize(size, Image.BICUBIC)
    # radial_gradient reads ~181 at the edge midpoints: fade to 0 there so the layer has no visible edge
    mask = mask.point(lambda v: int(max(0.0, 1 - v / 181) ** 1.6 * 255 * alpha))
    layer = Image.new("RGBA", size, rgb(color, 0))
    layer.putalpha(mask)
    return layer


def background(w, h):
    img = Image.new("RGBA", (w, h), rgb(BG))
    top, low = rgb(BG), rgb(BG_LOW)
    d = ImageDraw.Draw(img)
    for y in range(h):  # BG -> BG_LOW, like the LiftDays splash
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top[:3], low[:3])) + (255,))
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g = ImageDraw.Draw(grid)
    for x in range(0, w, 40):
        g.line([(x, 0), (x, h)], fill=(255, 255, 255, 9))
    for y in range(0, h, 40):
        g.line([(0, y), (w, y)], fill=(255, 255, 255, 9))
    img.alpha_composite(grid)
    img.alpha_composite(glow((1100, 900), LIME, 0.16), (-550, -450))
    img.alpha_composite(glow((1100, 900), CYAN, 0.12), (w - 550, h - 450))
    return img


def rounded(im, radius):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius, fill=255)
    out = im.copy()
    out.putalpha(mask)
    return out


def paste_with_shadow(canvas, im, xy, radius=22):
    shadow = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([40, 52, 40 + im.width, 52 + im.height], radius, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(shadow, (xy[0] - 40, xy[1] - 40))
    framed = rounded(im, radius)
    canvas.alpha_composite(framed, xy)
    ImageDraw.Draw(canvas).rounded_rectangle([xy[0], xy[1], xy[0] + im.width - 1, xy[1] + im.height - 1], radius,
                                             outline=rgb(BORDER), width=2)


def wrap(draw, text, fnt, max_w):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def text_block(img, d, p, images, lx, top, right, sizes):
    """Icon, kicker, name, tagline and stack chips. Returns the y below the chips."""
    icon_s, kick_s, name_s, tag_s, chip_s = sizes
    icon = Image.open(os.path.join(images, "app-icon.png")).convert("RGBA").resize((icon_s, icon_s), Image.LANCZOS)
    img.alpha_composite(icon, (lx, top))
    y = top + icon_s + 30
    d.text((lx, y), p["kicker"], font=font("mono", kick_s), fill=rgb(CYAN))
    y += kick_s + 12
    d.text((lx - 3, y), p["name"], font=font("bold", name_s), fill=rgb(TEXT))
    y += round(name_s * 1.38)
    f_tag = font("medium", tag_s)
    for line in wrap(d, p["tagline"], f_tag, right - lx):
        d.text((lx, y), line, font=f_tag, fill=rgb(MUTED))
        y += round(tag_s * 1.39)
    f_chip = font("mono", chip_s)
    chip_h, pad_x = round(chip_s * 2.27), round(chip_s * 0.93)
    cx, cy = lx, y + 30
    for chip in p["chips"]:
        tw = d.textlength(chip, font=f_chip)
        if cx + tw + 2 * pad_x > right:
            cx, cy = lx, cy + chip_h + 12
        d.rounded_rectangle([cx, cy, cx + tw + 2 * pad_x, cy + chip_h], chip_h // 2, fill=rgb(SURFACE), outline=rgb(BORDER), width=2)
        d.text((cx + pad_x, cy + (chip_h - chip_s) / 2 - 1), chip, font=f_chip, fill=rgb(LIME if chip == p["chips"][0] else TEXT))
        cx += tw + 2 * pad_x + 10
    return cy + chip_h


def accent_bar(img):
    w, h = img.size
    ImageDraw.Draw(img).rectangle([0, h - 4, w, h], fill=rgb(LIME))  # lime fading into cyan, like the SVG panels
    fade = Image.linear_gradient("L").rotate(90, expand=True).resize((w, 4)).transpose(Image.FLIP_LEFT_RIGHT)
    cyan = Image.new("RGBA", (w, 4), rgb(CYAN))
    cyan.putalpha(fade)
    img.alpha_composite(cyan, (0, h - 4))


def screens(images, names, height):
    out = []
    for name in names:
        s = Image.open(os.path.join(images, name)).convert("RGBA")
        out.append(s.resize((round(s.width * height / s.height), height), Image.LANCZOS))
    return out


def banner(key, repo, out_dir):
    p = PROJECTS[key]
    images = os.path.join(repo, "docs", "images")

    # Desktop: text on the left, three store shots on the right with the middle one raised.
    img = background(W, H)
    d = ImageDraw.Draw(img)
    shots = screens(images, p["screens"], 500)
    sw, gap = shots[0].width, 22
    x = W - 52 - (3 * sw + 2 * gap)
    for i, s in enumerate(shots):
        paste_with_shadow(img, s, (x + i * (sw + gap), 70 - (26 if i == 1 else 0)))
    text_block(img, d, p, images, 64, 72, x - 40, (104, 15, 62, 23, 15))
    accent_bar(img)
    save(img, out_dir, p["out"])

    # Phone: text on top, the three shots below.
    mw, mh = 720, 1400  # cropped to fit below
    img = background(mw, mh)
    d = ImageDraw.Draw(img)
    bottom = text_block(img, d, p, images, 40, 44, mw - 40, (96, 18, 66, 27, 18))
    gap = 16
    sw = (mw - 2 * 32 - 2 * gap) // 3
    shots = screens(images, p["screens"], round(sw * 1043 / 480))
    top = bottom + 56
    for i, s in enumerate(shots):
        paste_with_shadow(img, s, (32 + i * (s.width + gap), top - (20 if i == 1 else 0)), radius=18)
    img = img.crop((0, 0, mw, top + shots[0].height + 44))
    accent_bar(img)
    save(img, out_dir, p["out"].replace("-banner.jpg", "-banner-mobile.jpg"))


def save(img, out_dir, name):
    path = os.path.join(out_dir, name)
    img.convert("RGB").save(path, quality=88, optimize=True, progressive=True)
    print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--liftdays", default=os.path.join(ROOT, "..", "LiftDays"), help="path to a LiftDays clone")
    ap.add_argument("--gardenguide", default=os.path.join(ROOT, "..", "GardenGuide"), help="path to a GardenGuide clone")
    args = ap.parse_args()
    out = os.path.join(ROOT, "assets", "screens")
    os.makedirs(out, exist_ok=True)
    banner("liftdays", args.liftdays, out)
    banner("gardenguide", args.gardenguide, out)
