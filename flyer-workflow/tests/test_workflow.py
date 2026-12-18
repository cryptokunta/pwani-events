"""Basic tests for flyer workflow input parsing and rules. Run:
    python3 -m unittest discover -s flyer-workflow/tests -v
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.dirname(HERE)
sys.path.insert(0, WF)

import scrape_flyers as sf  # noqa: E402
import generate_flyers as gf  # noqa: E402

SAMPLES = os.path.join(WF, "samples")


class ParseListings(unittest.TestCase):
    def test_csv_sample(self):
        rows, errors = sf.load_listings(os.path.join(SAMPLES, "netcom-listings.csv"))
        self.assertEqual(len(rows), 5)
        self.assertEqual(len(errors), 1)
        self.assertIn("not-a-date", errors[0])
        first = rows[0]
        self.assertEqual(first["day"], "sat")
        self.assertEqual(first["month"], "2026-12")
        self.assertTrue(first["image_url"].startswith("file://"))
        self.assertTrue(os.path.exists(first["image_url"][7:]))

    def test_json_sample_aliases_and_dates(self):
        rows, errors = sf.load_listings(os.path.join(SAMPLES, "netcom-listings.json"))
        self.assertEqual(errors, [])
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["date"], "2026-12-04")  # 04/12/2026 is day-first
        self.assertEqual(rows[0]["day"], "fri")
        self.assertEqual(rows[1]["day"], "sun")
        self.assertTrue(rows[2]["page_url"].startswith("https://www.facebook.com/"))  # post_url alias
        self.assertTrue(rows[2]["image_url"].startswith("file://"))  # flyer_url alias
        self.assertTrue(rows[1]["id"].startswith("lot-12-courtyard"))  # generated id

    def test_json_plain_list(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump([{"date": "2026-12-06", "venue": "V", "title": "T", "url": "https://example.org/e"}], fh)
        rows, errors = sf.load_listings(fh.name)
        os.unlink(fh.name)
        self.assertEqual(errors, [])
        self.assertEqual(rows[0]["page_url"], "https://example.org/e")

    def test_bad_rows(self):
        for raw in ({}, {"date": "2026-12-06"}, {"venue": "V", "date": "2026-12-06"},
                    {"venue": "V", "date": "2026-12-06", "image_url": "ftp://x/y.jpg"}):
            with self.assertRaises(ValueError):
                sf.normalize_row(raw, 1)


class Rules(unittest.TestCase):
    def test_social_filter(self):
        self.assertTrue(sf.is_social({"category": "market", "venue": "Club Road Market", "title": ""}))
        self.assertFalse(sf.is_social({"category": "nightlife", "venue": "X", "title": "Y"}))
        self.assertFalse(sf.is_social({"category": "", "venue": "Tapas Gold", "title": "Electric Friday DJ Celina"}))
        self.assertTrue(sf.is_social({"category": "", "venue": "Pawnee Library", "title": "Poetry Afternoon"}))

    def test_facebook_detection(self):
        self.assertTrue(sf.is_facebook("https://www.facebook.com/groups/x/posts/1"))
        self.assertTrue(sf.is_facebook("https://m.facebook.com/events/1"))
        self.assertFalse(sf.is_facebook("https://example.org/facebook.com"))

    def test_find_flyer_in_html(self):
        html = '<meta property="og:image" content="/img/poster.jpg"><img src="logo.png" width="10" height="10">'
        self.assertEqual(sf.find_flyer_in_html(html, "https://example.org/events/1"), "https://example.org/img/poster.jpg")
        html2 = '<img src="a.png" width="50" height="50"><img src="flyer-big.png" width="400" height="600">'
        self.assertEqual(sf.find_flyer_in_html(html2, "https://example.org/"), "https://example.org/flyer-big.png")
        self.assertIsNone(sf.find_flyer_in_html("<p>none</p>", "https://example.org/"))

    def test_image_sniff(self):
        self.assertEqual(sf.image_ext(b"\xff\xd8\xff\xe0", "image/jpeg", "x"), ".jpg")
        self.assertEqual(sf.image_ext(b"\x89PNG\r\n\x1a\n", "", "x"), ".png")
        self.assertIsNone(sf.image_ext(b"<html>", "text/html", "x"))

    def test_offline_run_writes_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            listing = sf.run(os.path.join(SAMPLES, "netcom-listings.csv"), tmp, 0, False, False, True)
            got = sorted(e["flyer"] for e in listing["events"] if e["flyer"])
            self.assertEqual(got, ["flyers/2026-12/sat/sat-farmers-market.jpg",
                                   "flyers/2026-12/sat/sat-mural.jpg",
                                   "flyers/2026-12/sun/sun-poetry.jpg"])
            statuses = {e["id"]: e["status"] for e in listing["events"]}
            self.assertEqual(statuses["sun-fb-no-image"], "needs_image_url")
            self.assertEqual(statuses["thu-club-night"], "skipped")
            self.assertTrue(os.path.exists(os.path.join(tmp, "flyers", "events.json")))

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            sf.run(os.path.join(SAMPLES, "netcom-listings.json"), tmp, 0, True, False, True)
            self.assertEqual(os.listdir(tmp), [])


class Generator(unittest.TestCase):
    def test_load_events_skips_rows_with_flyers(self):
        rows = gf.load_events(os.path.join(SAMPLES, "events-without-artwork.json"))
        self.assertEqual(len(rows), 4)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"events": [{"date": "2026-12-05", "venue": "A", "flyer": "x.jpg"},
                                   {"date": "2026-12-05", "venue": "B"}]}, fh)
        rows = gf.load_events(fh.name)
        os.unlink(fh.name)
        self.assertEqual([r["venue"] for r in rows], ["B"])

    def test_prompt_contains_details(self):
        p = gf.build_prompt({"date": "2026-12-05", "venue": "Pawnee Green", "title": "Saturday Farmers Market",
                             "time": "From 8 am"})
        for bit in ("PAWNEE GREEN", "SATURDAY FARMERS MARKET", "SATURDAY 5TH DECEMBER", "From 8 am", "SAMPLE"):
            self.assertIn(bit, p)

    def test_ordinals(self):
        self.assertEqual([gf.ordinal(n) for n in (1, 2, 3, 4, 11, 12, 13, 21, 22)],
                         ["1st", "2nd", "3rd", "4th", "11th", "12th", "13th", "21st", "22nd"])

    def test_local_render(self):
        img = gf.render_local({"date": "2026-12-06", "venue": "Town Hall Lawn", "title": "Craft Fair"})
        self.assertEqual(img.size, (1080, 1350))


if __name__ == "__main__":
    unittest.main()
