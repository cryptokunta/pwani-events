# Flyer workflow (Pwani Events)

Two ways to get flyer artwork onto the events page (`index.html`):

- **Path 1, scraper** (`scrape_flyers.py`): pulls existing flyers listed by Net&Com (CSV or JSON) from public web pages, and from Facebook group posts when the listing includes the post's public image URL.
- **Path 2, generator** (`generate_flyers.py`): makes a matching flyer for any social event that has no artwork. Local drawing with Pillow works offline and is free. An optional image API backend exists but is off by default.

Both write images as `flyers/<YYYY-MM>/<fri|sat|sun>/<id>.jpg` and a listing the page can use.

Requirements: Python 3.9+ and Pillow (`pip install pillow`). Path 1 uses only the Python standard library.

## Path 1: scraper

```bash
cd flyer-workflow
# plan only, download nothing
python3 scrape_flyers.py samples/netcom-listings.csv --out .. --dry-run
# real run: images go to ../flyers/<YYYY-MM>/<day>/, listing to ../flyers/events.json
python3 scrape_flyers.py samples/netcom-listings.csv --out ..
python3 scrape_flyers.py samples/netcom-listings.json --out ..
```

Options: `--delay SECONDS` (per host, default 3), `--dry-run`, `--include-clubs`, `--all-days` (keep Mon-Thu too).

### Input formats

CSV header (column order free; extra columns ignored):

```
id,date,venue,title,category,page_url,image_url,source,notes
```

JSON: a list of the same objects, or `{"listings": [...]}` / `{"events": [...]}`.

| Field | Required | Notes |
|---|---|---|
| `date` | yes | `YYYY-MM-DD`, or `DD/MM/YYYY`, `DD.MM.YYYY`, `DD-MM-YYYY`. Sets the month folder and day folder. |
| `venue`, `title` | one of them | |
| `page_url` | one of page/image | Event page or post. Aliases: `url`, `link`, `post_url`, `event_url`. |
| `image_url` | one of page/image | Direct flyer image. Aliases: `flyer_url`, `image`, `img`. A bare relative path is read as a local file next to the listings file. |
| `category` | no | Social categories kept: social, meetup, market, food, food-pop-up, arts, workshop, run-club, networking, family, community, talk, sports. Anything else is dropped. With no category, club words (club, DJ, lounge, party, ...) cause a drop. |
| `id` | no | Used as the file name; generated from venue, title and date if missing. |
| `source`, `notes` | no | Carried into the output listing. |

Sample inputs: `samples/netcom-listings.csv`, `samples/netcom-listings.json`. They point at local fixture images in `samples/fixtures/`, so the demo runs offline.

### How it finds the flyer

1. If `image_url` is given, download it.
2. Otherwise fetch `page_url` and use `og:image`, `twitter:image`, `link rel=image_src`, or the largest `<img>` whose name mentions flyer, poster or event.
3. Check the bytes really are JPEG, PNG, WebP or GIF before saving.

Each output row gets a `status`: `downloaded`, `dry_run`, `skipped`, `needs_image_url`, `blocked_by_robots`, `login_required`, `no_image_found`, `not_an_image`, `error`.

### Politeness and limits

- **robots.txt** is checked for every public URL, including image hosts. If robots.txt cannot be read (other than 404), the URL is skipped.
- **Rate limit**: at least 3 s between requests to the same host (plus robots.txt fetches). Change with `--delay`.
- **Facebook**: only publicly accessible content, and only through the image URLs Net&Com puts in the listings. The scraper does not log in, send cookies, open private groups, or work around login walls or access controls. A Facebook `page_url` without an `image_url` is recorded as `needs_image_url` and skipped; a redirect to a login page is recorded as `login_required`. If Facebook or its image CDN disallows the bot in robots.txt, those images are skipped too.
- Only collect flyers you have the right to republish.

## Path 2: generator

```bash
cd flyer-workflow
# local, offline, free (default)
python3 generate_flyers.py samples/events-without-artwork.json --out generated --site-layout
# only write the prompts (for review or an external image tool)
python3 generate_flyers.py samples/events-without-artwork.json --out generated --prompts-only
```

- Input: JSON or CSV of events (`date`, `venue`, `title`, optional `area`, `time`, `performers`, `contact`, `id`). Rows that already have a `flyer` are skipped, so you can feed it `flyers/events.json` from Path 1 and only the events without artwork get a flyer.
- Output: `generated/<id>.jpg`, `generated/prompts.json`, `generated/manifest.json`, and with `--site-layout` also `generated/flyers/<YYYY-MM>/<day>/<id>.jpg`.
- Every generated flyer has a **SAMPLE** label in the corner (change with `--label`).
- Style: see `STYLE-NOTES.md` (study of the four real Mombasa flyers) and `prompt-template.txt`. The script fills the template per event and saves the prompts.
- Sample output: four flyers in `generated/` for placeholder events (Saturday Farmers Market, Night Market Tacos, Craft Fair, Bike Repair Clinic).

Optional image API (not used, nothing was called):

```bash
FLYER_IMAGE_API_URL=... FLYER_IMAGE_API_KEY=... python3 generate_flyers.py events.json --backend api
```

It POSTs `{"prompt": ..., "size": "1080x1350"}` and accepts an image response or JSON with base64 data. It may cost money, so only use it with the owner's approval.

## How the output feeds the events page

1. Run Path 1 on Net&Com's listings, then Path 2 on the rows in `flyers/events.json` that have no `flyer`.
2. Copy chosen generated flyers from `generated/flyers/...` into the site's `flyers/...`.
3. In `index.html`, each event cell holds the venue, the short title and the flyer:
   `<td class="ev-cell"><p class="cap"><b>Venue</b><br>Short title</p><a href="flyers/2026-12/sat/id.jpg"><img src="flyers/2026-12/sat/id.jpg" ...></a></td>`
   Put it in the Friday, Saturday or Sunday row by the `day` field, and add a line to the "All Events At A Glance" directory.
4. Keep social events only. Mark samples and placeholders.

## Tests

```bash
python3 -m unittest discover -s flyer-workflow/tests -v
```
