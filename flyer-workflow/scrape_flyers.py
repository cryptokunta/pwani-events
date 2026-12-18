#!/usr/bin/env python3
"""Path 1 - flyer scraper for Pwani Events.

Reads the listings Net&Com supplies (CSV or JSON), downloads flyer images from
public web pages (or from image URLs given in the listings, including public
Facebook group posts), and writes a normalized events listing plus images under
flyers/<YYYY-MM>/<day>/.

Rules built in:
  * robots.txt is checked for every URL on public sites.
  * Requests are rate-limited per host (default 3 s between requests).
  * No logins, cookies or access-control bypass. A page that needs a login
    (typical for Facebook) is recorded as "needs_image_url" and skipped.
  * Club / nightlife listings are dropped by default (social events only).

Usage:
  python3 scrape_flyers.py samples/netcom-listings.csv --out .. --dry-run
  python3 scrape_flyers.py samples/netcom-listings.json --out ..
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser

USER_AGENT = "PwaniEventsFlyerBot/1.0 (+social events board; respects robots.txt)"
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
WEEKEND = {"fri", "sat", "sun"}
SOCIAL_CATEGORIES = {
    "social", "meetup", "market", "food", "food-pop-up", "arts", "workshop",
    "run-club", "networking", "family", "community", "talk", "sports",
}
CLUB_WORDS = re.compile(
    r"\b(club|nightclub|nightlife|dj|mc|vj|lounge|disco|party|rave|afterparty)\b", re.I
)
FIELDS = [
    "id", "date", "venue", "title", "category", "page_url", "image_url", "source", "notes",
]
MAX_BYTES = 8 * 1024 * 1024


# ---------------------------------------------------------------- input parsing
def _clean(v) -> str:
    return "" if v is None else str(v).strip()


def parse_date(value: str) -> dt.date:
    value = _clean(value)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%d-%m-%Y"):
        try:
            return dt.datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"unrecognised date: {value!r} (use YYYY-MM-DD)")


def normalize_row(raw: dict, index: int, base_dir: str | None = None) -> dict:
    row = {k.lower().strip(): _clean(v) for k, v in raw.items() if k}
    alias = {
        "url": "page_url", "link": "page_url", "post_url": "page_url",
        "event_url": "page_url", "flyer_url": "image_url", "image": "image_url",
        "img": "image_url", "name": "title", "event": "title", "event_title": "title",
        "place": "venue", "location": "venue",
    }
    for src, dst in alias.items():
        if row.get(src) and not row.get(dst):
            row[dst] = row[src]
    out = {f: row.get(f, "") for f in FIELDS}
    if not out["venue"] and not out["title"]:
        raise ValueError(f"row {index}: needs a venue or a title")
    if not out["date"]:
        raise ValueError(f"row {index}: missing date")
    d = parse_date(out["date"])
    out["date"] = d.isoformat()
    out["month"] = d.strftime("%Y-%m")
    out["day"] = DAYS[d.weekday()]
    if not out["page_url"] and not out["image_url"]:
        raise ValueError(f"row {index}: needs page_url or image_url")
    for key in ("page_url", "image_url"):
        # A bare relative path is a local file, resolved against the listings file.
        if out[key] and base_dir and not urllib.parse.urlparse(out[key]).scheme:
            local = out[key] if os.path.isabs(out[key]) else os.path.join(base_dir, out[key])
            out[key] = "file://" + urllib.request.pathname2url(os.path.abspath(local))
        if out[key] and urllib.parse.urlparse(out[key]).scheme not in ("http", "https", "file"):
            raise ValueError(f"row {index}: {key} must be http(s): {out[key]!r}")
    if not out["id"]:
        base = f"{out['venue']}-{out['title']}-{out['date']}"
        out["id"] = slugify(base) or f"event-{index}"
    return out


def load_listings(path: str) -> tuple[list[dict], list[str]]:
    """Return (valid rows, error messages). CSV or JSON, detected by extension/content."""
    with open(path, encoding="utf-8-sig") as fh:
        text = fh.read()
    stripped = text.lstrip()
    if path.lower().endswith(".json") or stripped[:1] in "[{":
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get("listings", data.get("events", []))
        if not isinstance(data, list):
            raise ValueError("JSON must be a list, or an object with a 'listings' list")
        raws = data
    else:
        raws = list(csv.DictReader(io.StringIO(text)))
    rows, errors = [], []
    base_dir = os.path.dirname(os.path.abspath(path))
    for i, raw in enumerate(raws, start=1):
        try:
            rows.append(normalize_row(raw, i, base_dir))
        except (ValueError, AttributeError) as exc:
            errors.append(str(exc))
    return rows, errors


def slugify(text: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text[:80]


def is_social(row: dict) -> bool:
    cat = row.get("category", "").lower().strip()
    if cat:
        return cat in SOCIAL_CATEGORIES
    return not CLUB_WORDS.search(f"{row.get('venue', '')} {row.get('title', '')}")


# ---------------------------------------------------------------- fetching
class Fetcher:
    def __init__(self, delay: float = 3.0, timeout: float = 20.0):
        self.delay = delay
        self.timeout = timeout
        self.last: dict[str, float] = {}
        self.robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}

    def _wait(self, host: str) -> None:
        prev = self.last.get(host)
        if prev is not None:
            wait = self.delay - (time.monotonic() - prev)
            if wait > 0:
                time.sleep(wait)
        self.last[host] = time.monotonic()

    def allowed(self, url: str) -> bool:
        parts = urllib.parse.urlparse(url)
        if parts.scheme == "file":
            return True
        root = f"{parts.scheme}://{parts.netloc}"
        if root not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                self._wait(parts.netloc)
                req = urllib.request.Request(root + "/robots.txt", headers={"User-Agent": USER_AGENT})
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    rp.parse(resp.read(512 * 1024).decode("utf-8", "replace").splitlines())
                self.robots[root] = rp
            except urllib.error.HTTPError as exc:
                # 404: no robots file, allowed. 401/403: treat as disallowed.
                self.robots[root] = rp if exc.code == 404 else None
                if exc.code == 404:
                    rp.parse([])
            except Exception:
                self.robots[root] = None
        rp = self.robots[root]
        return bool(rp and rp.can_fetch(USER_AGENT, url))

    def get(self, url: str) -> tuple[bytes, str]:
        parts = urllib.parse.urlparse(url)
        if parts.scheme == "file":
            with urllib.request.urlopen(url) as resp:
                return resp.read(MAX_BYTES), resp.headers.get_content_type()
        self._wait(parts.netloc)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            final = resp.geturl()
            if is_login_url(final):
                raise PermissionError("redirected to a login page")
            return resp.read(MAX_BYTES), resp.headers.get_content_type()


def is_login_url(url: str) -> bool:
    p = urllib.parse.urlparse(url)
    return "login" in p.path.lower() or "checkpoint" in p.path.lower()


def is_facebook(url: str) -> bool:
    host = urllib.parse.urlparse(url).netloc.lower()
    return host.endswith("facebook.com") or host.endswith("fb.com") or host.endswith("fb.watch")


class _ImageFinder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta: dict[str, str] = {}
        self.imgs: list[tuple[str, int]] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            key = (a.get("property") or a.get("name") or "").lower()
            if key in ("og:image", "og:image:url", "twitter:image") and a.get("content"):
                self.meta.setdefault(key, a["content"])
        elif tag == "link" and (a.get("rel") or "").lower() == "image_src" and a.get("href"):
            self.meta.setdefault("image_src", a["href"])
        elif tag == "img" and (a.get("src") or a.get("data-src")):
            try:
                area = int(a.get("width") or 0) * int(a.get("height") or 0)
            except ValueError:
                area = 0
            self.imgs.append((a.get("src") or a.get("data-src"), area))


def find_flyer_in_html(html: str, base_url: str) -> str | None:
    f = _ImageFinder()
    f.feed(html)
    for key in ("og:image", "og:image:url", "twitter:image", "image_src"):
        if key in f.meta:
            return urllib.parse.urljoin(base_url, f.meta[key])
    flyers = [i for i in f.imgs if re.search(r"flyer|poster|event", i[0], re.I)]
    pool = flyers or f.imgs
    if not pool:
        return None
    best = max(pool, key=lambda i: i[1])
    return urllib.parse.urljoin(base_url, best[0])


def image_ext(data: bytes, ctype: str, url: str) -> str | None:
    if data[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return ".gif"
    return None


# ---------------------------------------------------------------- main flow
def run(input_path: str, out_root: str, delay: float, dry_run: bool,
        include_clubs: bool, weekend_only: bool) -> dict:
    rows, errors = load_listings(input_path)
    fetcher = Fetcher(delay=delay)
    results = []
    for row in rows:
        rec = dict(row)
        rec.update({"flyer": "", "status": "", "detail": ""})
        if weekend_only and row["day"] not in WEEKEND:
            rec.update(status="skipped", detail=f"not Fri/Sat/Sun ({row['day']})")
            results.append(rec); continue
        if not include_clubs and not is_social(row):
            rec.update(status="skipped", detail="club/nightlife or non-social category")
            results.append(rec); continue

        image_url = row["image_url"]
        try:
            if not image_url:
                page = row["page_url"]
                if is_facebook(page):
                    rec.update(status="needs_image_url",
                               detail="Facebook page: supply the post's public image_url in the listing")
                    results.append(rec); continue
                if not fetcher.allowed(page):
                    rec.update(status="blocked_by_robots", detail=page)
                    results.append(rec); continue
                if dry_run:
                    rec.update(status="dry_run", detail=f"would fetch page {page}")
                    results.append(rec); continue
                body, ctype = fetcher.get(page)
                if ctype.startswith("image/"):
                    data, image_url = body, page
                else:
                    image_url = find_flyer_in_html(body.decode("utf-8", "replace"), page) or ""
                    if not image_url:
                        rec.update(status="no_image_found", detail=page)
                        results.append(rec); continue
                    data = None
            else:
                data = None
            if data is None:
                if not dry_run and not fetcher.allowed(image_url):
                    rec.update(status="blocked_by_robots", detail=image_url)
                    results.append(rec); continue
                if dry_run:
                    rec.update(status="dry_run", detail=f"would download {image_url}")
                    results.append(rec); continue
                data, ctype = fetcher.get(image_url)
            ext = image_ext(data, ctype, image_url)
            if not ext:
                rec.update(status="not_an_image", detail=image_url)
                results.append(rec); continue
            rel_dir = os.path.join("flyers", row["month"], row["day"])
            os.makedirs(os.path.join(out_root, rel_dir), exist_ok=True)
            name = f"{slugify(row['id'])}{ext}"
            rel = os.path.join(rel_dir, name).replace(os.sep, "/")
            with open(os.path.join(out_root, rel), "wb") as fh:
                fh.write(data)
            rec.update(flyer=rel, status="downloaded", detail=f"{len(data)} bytes",
                       sha256=hashlib.sha256(data).hexdigest())
        except PermissionError as exc:
            rec.update(status="login_required", detail=str(exc))
        except (urllib.error.URLError, OSError, ValueError) as exc:
            rec.update(status="error", detail=str(exc)[:200])
        results.append(rec)

    listing = {
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source_file": os.path.basename(input_path),
        "events": results,
        "input_errors": errors,
    }
    if not dry_run:
        os.makedirs(os.path.join(out_root, "flyers"), exist_ok=True)
        with open(os.path.join(out_root, "flyers", "events.json"), "w", encoding="utf-8") as fh:
            json.dump(listing, fh, indent=2, ensure_ascii=False)
    return listing


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="Net&Com listings file (.csv or .json)")
    ap.add_argument("--out", default="..", help="site root that holds flyers/ (default: repo root)")
    ap.add_argument("--delay", type=float, default=3.0, help="seconds between requests to one host")
    ap.add_argument("--dry-run", action="store_true", help="parse and plan only; download nothing")
    ap.add_argument("--include-clubs", action="store_true", help="keep club/nightlife listings")
    ap.add_argument("--all-days", action="store_true", help="keep Mon-Thu listings too")
    a = ap.parse_args(argv)
    listing = run(a.input, a.out, a.delay, a.dry_run, a.include_clubs, not a.all_days)
    for e in listing["events"]:
        print(f"{e['status']:<18} {e['date']} {e['day']}  {e['venue']} - {e['title']}  {e['flyer'] or e['detail']}")
    for err in listing["input_errors"]:
        print("INPUT ERROR:", err, file=sys.stderr)
    return 1 if listing["input_errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
