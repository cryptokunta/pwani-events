# Style notes: coastal Kenya (Mombasa) event flyers

Studied from the four real flyers supplied in `flyers/2026-12/`:

| File | Venue on flyer | Title on flyer | Date on flyer |
|---|---|---|---|
| `fri/gate_24_09.JPG` | Club Golden Gate, Mtwapa | Bango Dera Night (Asili Band presents), live Jimmy Ngala Mwenyewe | Every Thursday |
| `fri/yacht_16_10.JPG` | The Yacht Lounge & Grill, Mtwapa opp. Lambada | Friday Flight / Vibes on Vibes | Fri 16th Oct |
| `sun/tapas_04_12.JPG` | Tapaz Gold, Nyali Center, Links Road Mombasa | Electric Friday, vibes by DJ Celina | 4th Dec, Fri |
| `sun/tapas_12_12.JPG` | Tapas Gold, Nyali Centre | Friday Night Live by Dr. Fred | Friday 11th December 2026 |

All four are club / nightlife flyers, so they are **not** listed on the social-events page. They are used only as style references.

## What they share

- **Portrait poster**, roughly 3:4 to 4:5 (453x618, 454x605, 454x571, 450x460). Made to be forwarded on WhatsApp and viewed on a phone.
- **Bold venue name**: at the top as a logo (Tapas Gold, both flyers) or in a band under the title (Club Golden Gate Mtwapa, The Yacht Lounge & Grill). Heavy condensed or serif capitals, often gold or yellow.
- **Huge event title** in the middle: "BANGO DERA NIGHT", "FRIDAY FLIGHT", "ELECTRIC FRIDAY", "FRIDAY NIGHT LIVE". Thick letters with gradient fills (yellow to orange, silver), outlines, glow and drop shadows, often slightly slanted or brush-styled.
- **Date/time block**: a boxed or round badge ("4TH DEC FRI", "FRI 18TH OCT"), a brush banner ("EVERY THURSDAY"), or a pill strip ("FRIDAY 11TH DECEMBER, 2026").
- **Bright party colours** on dark backgrounds: black, deep purple, navy; accents in yellow, orange, red, gold, with neon green equalizer bars, spotlights, lens flares, bokeh.
- **Photo centrepiece**: a performer or host cut out in the middle (Yacht, both Tapas flyers).
- **Line-up lines**: "LIVE PERFORMANCE BY ...", "MUSIC BY ... HOSTED BY ...", "VIBEZ BY ...".
- **Bottom strip**: venue and address on one side, a contact or offer box on the other ("FREE ENTRY", "FREE WIFI", "FOR RESERVATIONS 0788 888 868"), plus small print (18+).
- **WhatsApp-style graphics**: emoji-like icons (location pin, phone), badges, ribbons, high contrast, everything centred and stacked.

## How the generator maps this

| Element | Local renderer (`generate_flyers.py`) |
|---|---|
| Canvas | 1080x1350 (4:5) JPEG, quality 82 |
| Venue | Anton condensed capitals at the top, accent colour, black outline, thin rule below |
| Title | Anton, up to 3 wrapped lines, alternating accent/white fill, coloured outline and shadow |
| Date block | Tilted banner with the weekday (Bangers) plus a round badge with day and month |
| Time | Under the banner when given |
| Colours | 5 dark-to-bright palettes (black/red, purple, navy, green, crimson) with yellow/orange accents, blurred light spots |
| Bottom strip | Black band with venue and area, optional contact box |
| Label | "SAMPLE" tag top-left on every generated flyer |

For social events the prompt template also asks for a welcoming community feel and no nightclub cues.
