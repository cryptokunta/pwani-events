#!/usr/bin/env python3
"""Path 2 - generative flyer creator for Pwani Events.

Makes flyers for social events that have no artwork, in the style of coastal
Kenya event flyers (see STYLE-NOTES.md): bold venue name, big event title,
a date/time block, bright colours, WhatsApp-poster composition.

Default backend is LOCAL and offline: it draws the flyer with Pillow, free.
Optional backend "api" calls an image API only if you pass --backend api AND set
FLYER_IMAGE_API_URL and FLYER_IMAGE_API_KEY. It is never used by default and
may cost money, so leave it off unless the owner approves.

Every generated flyer carries a small "SAMPLE" or "AUTO FLYER" label.

Usage:
  python3 generate_flyers.py samples/events-without-artwork.json --out generated
  python3 generate_flyers.py ../flyers/events.json --out generated   # rows lacking a flyer
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import urllib.request

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350  # 4:5 portrait, the WhatsApp-friendly poster shape
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
FONT_DIR = "/usr/share/fonts/truetype/sand-box/google"
FALLBACK_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

# Bright party palettes: (background top, background bottom, accent, accent 2, text)
PALETTES = [
    ((10, 10, 10), (60, 0, 0), (255, 214, 0), (230, 40, 20), (255, 255, 255)),
    ((35, 0, 70), (120, 0, 140), (255, 255, 255), (255, 150, 0), (255, 255, 255)),
    ((0, 20, 60), (0, 90, 160), (255, 220, 40), (255, 60, 120), (255, 255, 255)),
    ((0, 60, 40), (0, 120, 70), (255, 230, 80), (255, 90, 40), (255, 255, 255)),
    ((80, 0, 30), (200, 20, 60), (255, 210, 0), (255, 255, 255), (255, 255, 255)),
]

PROMPT_TEMPLATE = """Vertical 4:5 event flyer poster in the style of coastal Kenya (Mombasa) social-media event flyers.
Top: venue name "{venue}" in bold condensed capitals{venue_area}.
Centre: huge bold headline "{title}", heavy sans-serif or brush lettering with outline and drop shadow, slight italic slant.
{performers_line}Date/time block: a badge or banner reading "{date_text}"{time_text}.
Bottom strip: venue and area on the left{contact_text}.
Colours: bright party palette ({palette_words}), high contrast, dark background with light streaks, bokeh or spotlights.
Composition like a WhatsApp-forwarded poster: centred, stacked text blocks, bold and readable on a phone.
Social community event, welcoming, not a nightclub ad. No real brand logos. Spell all text exactly as given.
Small label in a corner: "{label}"."""


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path if os.path.exists(path) else FALLBACK_BOLD, size)
    except OSError:
        return ImageFont.load_default()


def load_events(path: str) -> list[dict]:
    with open(path, encoding="utf-8-sig") as fh:
        text = fh.read()
    if path.lower().endswith(".json") or text.lstrip()[:1] in "[{":
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get("events", data.get("listings", []))
        rows = data
    else:
        rows = list(csv.DictReader(io.StringIO(text)))
    out = []
    for r in rows:
        r = {str(k).lower().strip(): ("" if v is None else str(v).strip()) for k, v in r.items()}
        if r.get("flyer"):  # already has artwork (e.g. downloaded by Path 1)
            continue
        if r.get("status") in ("skipped",):
            continue
        if not r.get("date") or not (r.get("venue") or r.get("title")):
            continue
        out.append(r)
    return out


def ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def date_parts(iso: str) -> tuple[str, str, str, str]:
    d = dt.date.fromisoformat(iso)
    return d.strftime("%A").upper(), ordinal(d.day).upper(), d.strftime("%B").upper(), d.strftime("%Y-%m")


def build_prompt(ev: dict, label: str = "SAMPLE") -> str:
    dow, day, month, _ = date_parts(ev["date"])
    perf = ev.get("performers") or ev.get("hosts") or ""
    return PROMPT_TEMPLATE.format(
        venue=(ev.get("venue") or "").upper(),
        venue_area=f", area \"{ev['area']}\" below it" if ev.get("area") else "",
        title=(ev.get("title") or "").upper(),
        performers_line=f"Line-up: \"{perf}\".\n" if perf else "",
        date_text=f"{dow} {day} {month}",
        time_text=f", time \"{ev['time']}\"" if ev.get("time") else "",
        contact_text=f", contact \"{ev['contact']}\" on the right" if ev.get("contact") else "",
        palette_words="yellow, red and black" if not ev.get("palette") else ev["palette"],
        label=label,
    )


def fit_text(draw, text, font_name, max_w, start, min_size=28):
    size = start
    while size > min_size:
        f = font(font_name, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return font(font_name, min_size)


def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def gradient(top, bottom):
    img = Image.new("RGB", (W, H), top)
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(W):
            px[x, y] = c
    return img


def outlined(draw, xy, text, f, fill, outline, ow=6, anchor="mm"):
    draw.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=ow, stroke_fill=outline)


def render_local(ev: dict, label: str = "SAMPLE") -> Image.Image:
    idx = sum(map(ord, (ev.get("venue", "") + ev.get("title", "")))) % len(PALETTES)
    top, bottom, accent, accent2, text_c = PALETTES[idx]
    img = gradient(top, bottom)

    # light streaks / spotlights
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    for cx, cy, r, col in ((150, 250, 260, accent2), (950, 300, 240, accent), (540, 1250, 380, accent2)):
        g.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(c // 3 for c in col))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.blend(img, Image.composite(glow, img, glow.convert("L")), 0.55)
    d = ImageDraw.Draw(img)

    # venue block at top
    venue = (ev.get("venue") or "").upper()
    f = fit_text(d, venue, "Anton/Anton-Regular.ttf", W - 120, 120, 48)
    outlined(d, (W // 2, 120), venue, f, accent, (0, 0, 0), 5)
    if ev.get("area"):
        fa = font("Oswald/Oswald-VariableFont_wght.ttf", 46)
        d.text((W // 2, 205), ev["area"].upper(), font=fa, fill=text_c, anchor="mm")
    d.line((140, 250, W - 140, 250), fill=accent, width=6)

    # big title
    title = (ev.get("title") or "").upper()
    ft = font("Anton/Anton-Regular.ttf", 190)
    lines = wrap(d, title, ft, W - 120)
    while len(lines) > 3:
        ft = font("Anton/Anton-Regular.ttf", ft.size - 10)
        lines = wrap(d, title, ft, W - 120)
    ft = fit_text(d, max(lines, key=len), "Anton/Anton-Regular.ttf", W - 120, ft.size, 60)
    y = 520 - (len(lines) - 1) * ft.size * 0.5
    for i, line in enumerate(lines):
        col = accent if i % 2 == 0 else text_c
        outlined(d, (W // 2 + 8, y + 8), line, ft, (0, 0, 0), (0, 0, 0), 10)
        outlined(d, (W // 2, y), line, ft, col, accent2, 8)
        y += ft.size * 1.02

    # performers / hosts line
    perf = ev.get("performers") or ev.get("hosts") or ""
    if perf:
        fp = fit_text(d, perf.upper(), "Oswald/Oswald-VariableFont_wght.ttf", W - 160, 60, 30)
        d.text((W // 2, 830), perf.upper(), font=fp, fill=text_c, anchor="mm")

    # date/time block: tilted banner + round badge
    dow, day, month, _ = date_parts(ev["date"])
    banner = Image.new("RGBA", (760, 130), (0, 0, 0, 0))
    bd = ImageDraw.Draw(banner)
    bd.polygon([(30, 0), (760, 0), (730, 130), (0, 130)], fill=accent + (255,))
    fb = fit_text(bd, dow, "Bangers/Bangers-Regular.ttf", 680, 100, 50)
    bd.text((380, 65), dow, font=fb, fill=(10, 10, 10), anchor="mm")
    banner = banner.rotate(4, expand=True, resample=Image.BICUBIC)
    img.paste(banner, ((W - banner.width) // 2, 890), banner)
    d = ImageDraw.Draw(img)
    bx, by, br = 850, 960, 120
    d.ellipse((bx - br, by - br, bx + br, by + br), fill=accent2, outline=text_c, width=8)
    d.text((bx, by - 30), day, font=font("Anton/Anton-Regular.ttf", 80), fill=text_c, anchor="mm")
    d.text((bx, by + 45), month[:3], font=font("Oswald/Oswald-VariableFont_wght.ttf", 52), fill=text_c, anchor="mm")
    if ev.get("time"):
        d.text((W // 2 - 60, 1075), ev["time"].upper(), font=font("Oswald/Oswald-VariableFont_wght.ttf", 56),
               fill=accent, anchor="mm")

    # bottom strip
    d.rectangle((0, H - 150, W, H), fill=(0, 0, 0))
    d.rectangle((0, H - 150, W, H - 142), fill=accent)
    left = venue + (f", {ev['area'].upper()}" if ev.get("area") else "")
    fl = fit_text(d, left, "Oswald/Oswald-VariableFont_wght.ttf", 640, 48, 26)
    d.text((40, H - 75), left, font=fl, fill=text_c, anchor="lm")
    if ev.get("contact"):
        d.rounded_rectangle((700, H - 125, W - 30, H - 25), 14, fill=text_c)
        fc = fit_text(d, ev["contact"], "Oswald/Oswald-VariableFont_wght.ttf", 320, 50, 24)
        d.text(((700 + W - 30) // 2, H - 75), ev["contact"], font=fc, fill=(10, 10, 10), anchor="mm")

    # label
    flb = font("Oswald/Oswald-VariableFont_wght.ttf", 34)
    tw = d.textlength(label, font=flb)
    d.rectangle((20, 20, 40 + tw, 70), fill=(255, 255, 255))
    d.text((30, 45), label, font=flb, fill=(200, 0, 0), anchor="lm")
    return img


def render_api(ev: dict, prompt: str) -> bytes:
    """Optional image API backend. Only called with --backend api. May cost money."""
    url, key = os.environ.get("FLYER_IMAGE_API_URL"), os.environ.get("FLYER_IMAGE_API_KEY")
    if not url or not key:
        raise SystemExit("--backend api needs FLYER_IMAGE_API_URL and FLYER_IMAGE_API_KEY")
    body = json.dumps({"prompt": prompt, "size": f"{W}x{H}"}).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
        if resp.headers.get_content_type().startswith("image/"):
            return data
    payload = json.loads(data)
    import base64
    b64 = payload.get("b64") or payload["data"][0]["b64_json"]
    return base64.b64decode(b64)


def slugify(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:80]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="events JSON/CSV; rows that already have a 'flyer' are skipped")
    ap.add_argument("--out", default="generated", help="output folder")
    ap.add_argument("--backend", choices=["local", "api"], default="local")
    ap.add_argument("--label", default="SAMPLE", help="corner label text")
    ap.add_argument("--site-layout", action="store_true",
                    help="also save copies to <out>/flyers/<YYYY-MM>/<day>/ for the site")
    ap.add_argument("--prompts-only", action="store_true", help="write prompts.json and draw nothing")
    a = ap.parse_args(argv)

    events = load_events(a.input)
    os.makedirs(a.out, exist_ok=True)
    manifest, prompts = [], []
    for ev in events:
        prompt = build_prompt(ev, a.label)
        dow, _, _, month = date_parts(ev["date"])
        day = DAYS[dt.date.fromisoformat(ev["date"]).weekday()]
        name = slugify(ev.get("id") or f"{ev.get('venue','')}-{ev.get('title','')}-{ev['date']}")
        prompts.append({"id": name, "prompt": prompt})
        if a.prompts_only:
            continue
        path = os.path.join(a.out, f"{name}.jpg")
        if a.backend == "api":
            with open(path, "wb") as fh:
                fh.write(render_api(ev, prompt))
        else:
            render_local(ev, a.label).save(path, "JPEG", quality=82, optimize=True, progressive=True)
        rec = {"id": name, "date": ev["date"], "venue": ev.get("venue", ""), "title": ev.get("title", ""),
               "file": path, "label": a.label, "backend": a.backend}
        if a.site_layout:
            sd = os.path.join(a.out, "flyers", month, day)
            os.makedirs(sd, exist_ok=True)
            site_path = os.path.join(sd, f"{name}.jpg")
            Image.open(path).save(site_path, "JPEG", quality=82, optimize=True, progressive=True)
            rec["site_path"] = os.path.relpath(site_path, a.out).replace(os.sep, "/")
        manifest.append(rec)
        print("generated", path)
    with open(os.path.join(a.out, "prompts.json"), "w", encoding="utf-8") as fh:
        json.dump(prompts, fh, indent=2, ensure_ascii=False)
    if manifest:
        with open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2, ensure_ascii=False)
    print(f"{len(events)} event(s) without artwork; {len(manifest)} flyer(s) generated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
