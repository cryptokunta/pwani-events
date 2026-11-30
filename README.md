# Pawnee Events

A one-page weekly digest of **social events that aren’t clubs**, patterned after flyer-board city weeklies: posters grouped by category and then by date, with almost no copy beyond the event name and venue. Click a flyer to enlarge it.

This repository is a static scaffold. The sample city is **Pawnee**, and every listing is a clearly marked placeholder. Change the city, week range and events in `js/events.js`.

There is no build step. Open `index.html` in a browser (including from `file://`) or put the repo on GitHub Pages.

## Scope

**In scope:** run clubs, tech meetups, food pop-ups, arts, networking, business breakfasts, workshops, markets.

**Out of scope:** music, nightlife, club nights, DJ bills and regular bar programmes.

If a listing is primarily a night out, it does not belong here even if it happens to include food or a talk.

## Folder structure

```
index.html              # the weekly page
css/styles.css
js/events.js            # city, week range, categories and event data
js/app.js               # renders the page and the lightbox
assets/flyers/          # flyer images (SVG placeholders in this scaffold)
assets/favicon.svg
archive/                # previous weeks, one folder per ISO week
LICENSE                 # MIT
```

Event data lives in `js/events.js` (a script, not a fetched JSON file) so the page still works when opened as a local file.

## How to add an event

1. Drop a flyer into `assets/flyers/`. SVG, JPG or PNG is fine. A 3:4 portrait works best with the card layout. Give the file a stable kebab-case name.
2. Append an object to the `events` array in `js/events.js`:

   ```js
   {
     id: "saturday-farmers-market",   // unique, used by the lightbox
     name: "Saturday Farmers Market",
     venue: "Pawnee Green",
     date: "2026-12-05",              // YYYY-MM-DD
     category: "markets",             // must match a categories[].id
     flyer: "assets/flyers/saturday-farmers-market.svg",
     placeholder: false,              // set true only for sample slots
     alt: "Flyer for Saturday Farmers Market at Pawnee Green, Saturday 5 December"
   }
   ```

3. Use one of the existing category ids, in the published order:

   `run-clubs` · `tech-meetups` · `food-pop-ups` · `arts` · `networking` · `business-breakfasts` · `workshops` · `markets`

4. Keep card text to **name + venue**. Put any other detail on the flyer itself.
5. Write useful `alt` text (event, venue, date). Remove `placeholder: true` once a slot is real.
6. To retitle the edition, change `city`, `weekLabel`, `weekStart`, `weekEnd` and `isoWeek` at the top of `js/events.js`. Update the placeholder Open Graph tags in `index.html` (`og:url`, `og:image`) when the live site URL is known.
7. The submission button uses `submitMailto`. The default address is the placeholder `submit@example.com` — replace it before going live.

Reload `index.html` to check. No bundler, no install.

## Weekly publishing rhythm

Times below are **Africa/Nairobi (EAT, UTC+3)**.

| When | What |
| --- | --- |
| All week | Submissions stay open. |
| Wednesday | Cutoff for the coming Friday edition. Late flyers slip to the next week unless they are already designed and clearly in scope. |
| Thursday | Curation (scope check, date check, no duplicates) and flyer prep (crop, compress, alt text, add to `js/events.js`). |
| Friday morning | Publish the new week. Then archive the week you just replaced. |

A week runs Monday–Sunday and is filed under its ISO week number (`YYYY-WW`). The sample edition is **2026-W49** (30 Nov – 6 Dec 2026).

### Archiving the previous week

Before changing `js/events.js` for the new edition:

1. Create `archive/YYYY-WW/` for the week you are retiring (for example `archive/2026-W49/`).
2. Copy into it the then-current `index.html`, `css/`, `js/` and the flyer files that edition used (or the whole `assets/flyers/` folder for that week).
3. In the archived `js/events.js` and `index.html`, leave the week range as it was, so the snapshot stays honest.
4. Optionally add a short `archive/YYYY-WW/README.md` with the week label and a one-line note.
5. Update the live `js/events.js` with the new week’s events and header, then commit and push.

Archived weeks are self-contained static folders. They are not automatically linked from the live page in this scaffold; add links later if you want a public backfile.

### Pre-publish checklist

- [ ] Every listing is in scope (no music, nightlife or club nights).
- [ ] Every date falls inside the published Monday–Sunday week.
- [ ] Flyers are in `assets/flyers/` and paths in `js/events.js` are correct.
- [ ] Sample / leftover placeholders are removed, or still clearly marked `placeholder: true`.
- [ ] `city`, `weekLabel`, `weekStart`, `weekEnd` and `isoWeek` are updated.
- [ ] Alt text is present and specific.
- [ ] The free-submission callout is still visible and points at the right address.
- [ ] The previous week has been copied to `archive/YYYY-WW/`.
- [ ] The page has been checked on a narrow phone screen and with the keyboard (tab to a flyer, Enter to open, Esc to close).
- [ ] Push in time for Friday morning EAT.

## GitHub Pages

This repo is **public**, which is required for free GitHub Pages on a user account.

Pages is **not** enabled from this scaffold. To turn it on later:

1. On GitHub, open the repository → **Settings** → **Pages**.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
3. Set the branch to `main` and the folder to `/ (root)`.
4. Save. After a minute or two the site is at `https://cryptokunta.github.io/pawnee-events/`.

No GitHub Action is required. When the URL is live, put it in the `og:url` tag in `index.html`.

Custom domains, HTTPS and a repo rename are separate steps; leave them until you need them.

## Licence

MIT. See [LICENSE](LICENSE). Placeholder flyers in `assets/flyers/` were generated for this scaffold and are included under the same licence.
