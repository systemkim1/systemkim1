import datetime as dt
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app import advisory_feed as feed
from app.bulletins import payload, publish

NOW = dt.datetime(2026, 12, 30, 0, tzinfo=dt.timezone.utc)


def kev_data():
    return {"catalogVersion": "2026.12.29", "dateReleased": "2026-12-29T12:00:00Z", "count": 2,
            "vulnerabilities": [
                {"cveID": "CVE-2026-1111", "vendorProject": "A <script>", "product": "Test",
                 "dateAdded": "2026-12-29", "dueDate": "2027-01-12", "requiredAction": "Apply vendor update"},
                {"cveID": "CVE-2026-2222", "vendorProject": "B", "product": "Test",
                 "dateAdded": "2026-10-29", "dueDate": "2026-11-12", "requiredAction": "Update"},
            ]}


def nvd_row(identifier="CVE-2026-3333", status="Analyzed"):
    return {"cve": {"id": identifier, "vulnStatus": status, "published": "2026-12-20T01:00:00.000",
                    "lastModified": "2026-12-29T02:00:00.000"}}


def nvd_data(rows, start=0, total=None):
    return {"totalResults": len(rows) if total is None else total, "startIndex": start,
            "resultsPerPage": len(rows), "vulnerabilities": rows}


def fake_fetch(url):
    if url == feed.KEV_SOURCE:
        return kev_data()
    assert url.startswith(feed.NVD_API + "?")
    q = parse_qs(urlparse(url).query)
    keyword = q["keywordSearch"][0]
    assert q["lastModStartDate"][0].startswith("2026-10-01")
    if keyword in ("PaperCut", "Webmin"):
        return nvd_data([nvd_row(), nvd_row("CVE-2026-4444", "Rejected")])
    return nvd_data([])


class AdvisoryFeedTests(unittest.TestCase):
    def test_only_fixed_sources(self):
        with patch.object(feed.subprocess, "check_output") as fetch:
            for address in ("file:///tmp/invalid", "http://example.org",
                            feed.NVD_API + ".other?x=1", feed.KEV_SOURCE + "#x"):
                with self.assertRaises(ValueError):
                    feed.fetch_json(address)
            fetch.assert_not_called()
            fetch.return_value = b"{}302"
            with self.assertRaises(ValueError):
                feed.fetch_json(feed.KEV_SOURCE)
            fetch.return_value = b"{}200"
            self.assertEqual(feed.fetch_json(feed.NVD_API + "?startIndex=0"), {})
            with patch.object(feed, "MAX_BYTES", 1):
                with self.assertRaises(ValueError):
                    feed.fetch_json(feed.KEV_SOURCE)

    def test_review_links_and_filter(self):
        page = Path("scripts/bulletin.html").read_text(encoding="utf-8")
        for code in ["2026-161211", "2026-52728", "2020-15175", "2026-149358"]:
            self.assertIn("CVE-" + code, page)
        self.assertNotIn("COMMIT_ID", page)
        fragment = feed.render(feed.collect(fake_fetch, lambda _: None, NOW))
        self.assertIn("2026-12-30 09:00 KST", fragment)
        self.assertIn('id="query"', fragment)

    def test_kev_filter(self):
        data = feed.normalize_kev(kev_data(), NOW)
        self.assertEqual(data["catalog_count"], 2)
        self.assertEqual(data["recent_count"], 1)
        self.assertEqual(data["items"][0]["id"], "CVE-2026-1111")

    def test_kev_rejects_incomplete_or_duplicate(self):
        bad = kev_data()
        bad["count"] = 3
        with self.assertRaises(ValueError):
            feed.normalize_kev(bad, NOW)
        bad = kev_data()
        bad["vulnerabilities"][1]["cveID"] = "CVE-2026-1111"
        with self.assertRaises(ValueError):
            feed.normalize_kev(bad, NOW)

    def test_nvd_pagination(self):
        responses = iter([nvd_data([nvd_row()], total=2),
                          nvd_data([nvd_row("CVE-2026-5555")], start=1, total=2)])
        seen = []
        rows = feed.fetch_nvd_keyword("Webmin", NOW, lambda url: (seen.append(url), next(responses))[1], lambda _: None)
        self.assertEqual(len(rows), 2)
        self.assertEqual(parse_qs(urlparse(seen[1]).query)["startIndex"], ["1"])

    def test_nvd_rejects_partial(self):
        responses = iter([nvd_data([nvd_row()], total=2), nvd_data([], start=1, total=2)])
        with self.assertRaises(ValueError):
            feed.fetch_nvd_keyword("Webmin", NOW, lambda _: next(responses), lambda _: None)

    def test_dedup_and_exclusion(self):
        calls = []
        data = feed.collect(fake_fetch, calls.append, NOW)
        self.assertEqual(calls, [7] * len(feed.KEYWORDS))
        self.assertEqual(data["nvd"]["matches"], 1)
        self.assertEqual(data["nvd"]["items"][0]["keywords"], ["PaperCut", "Webmin"])
        self.assertTrue(data["nvd"]["items"][0]["modified_at"].endswith("Z"))

    def test_html_escape_and_static_publication(self):
        data = feed.collect(fake_fetch, lambda _: None, NOW)
        html = feed.render(data)
        self.assertIn("A &lt;script&gt;", html)
        self.assertNotIn("A <script>", html)
        self.assertIn("CVE-2026-3333", html)
        self.assertNotIn("CVE-2026-4444", html)
        source = Path("scripts/bulletin.html").resolve()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "site/security").mkdir(parents=True)
            (root / "scripts").mkdir()
            (root / "scripts/bulletin.html").write_bytes(source.read_bytes())
            import os
            old = Path.cwd()
            try:
                os.chdir(root)
                publish(data)
                dest = root / "site/security"
                self.assertEqual(json.loads((dest / "latest.json").read_bytes()), data)
                self.assertEqual(json.loads((dest / "index.json").read_bytes()), payload())
                page = (dest / "index.html").read_text()
                self.assertIn("CVE-2026-3333", page)
                self.assertNotIn("@FEED@", page)
                self.assertIn("26.0.8", page)
            finally:
                os.chdir(old)

    def test_source_failure_does_not_return_empty_success(self):
        def unavailable(url):
            if url == feed.KEV_SOURCE:
                return kev_data()
            raise OSError("source offline")
        with self.assertRaises(OSError):
            feed.collect(unavailable, lambda _: None, NOW)


if __name__ == "__main__":
    unittest.main()
