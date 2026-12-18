# Pwani Events (repo: pawnee-events)

A one-page flyer board of **social events that aren't clubs** on the Kenyan coast, laid out like a dense coastal events directory: black header with a free-to-post line, an "All Events At A Glance" directory, then a flyer dump grouped by **Friday, Saturday and Sunday**. Each event shows the venue, a short title and a clickable flyer. Plain HTML and a small CSS file, no JavaScript, no web fonts.

## Files

| Path | What |
|---|---|
| `index.html` | The events page |
| `css/styles.css` | Layout and styling |
| `assets/flyers/*.svg` | Placeholder flyers from the scaffold (weekend ones are used on the page) |
| `flyers/2026-12/` | Four real Mombasa flyers, kept as style references for the generator (club flyers, not listed) |
| `flyer-workflow/` | Path 1 scraper and Path 2 flyer generator, see `flyer-workflow/README.md` |
| `screenshots/` | Desktop and mobile renders of the page |
| `js/`, `archive/` | Earlier scaffold files, no longer loaded by the page |

## Current listings

All listings are placeholders from the scaffold sample data and are marked *(placeholder)*.

- Friday 4th December: Pawnee Library Lab (Frontend Friday), Harvest Square (Night Market Tacos), Lot 12 (Small Business Roundtable)
- Saturday 5th December: Pawnee Park (Weekend Long Run), West Market (Sourdough Stall), South Wall (Community Mural Day), Cycle Shed (Bike Repair Clinic), Pawnee Green (Saturday Farmers Market)
- Sunday 6th December: Lot 12 Courtyard (Community Potluck), Pawnee Library (Poetry Afternoon), Warehouse 7 (Zine-making Workshop), Town Hall Lawn (Craft Fair)

## Local preview

```bash
python3 -m http.server 8000
# open http://localhost:8000/
```
