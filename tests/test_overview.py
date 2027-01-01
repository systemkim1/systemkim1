import json
import tempfile
import unittest
from pathlib import Path

from app.overview import summarize


class Overview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.sha = "a" * 40
        stamp = "2026-12-31_233000"
        meta = dict(timestamp_slug=stamp, generated_at="2026-12-31T23:30:00Z",
                    run_url="https://github.com/systemkim1/systemkim1/actions/runs/123",
                    sha=self.sha, total_findings=1, repository="systemkim1/systemkim1", ref="main")
        item = dict(id="CVE-2026-1234", package="sqlite", tool="grype", severity="HIGH",
                    installed_version="3", target="PRIVATE_PATH", description="PRIVATE_LOG")
        self.save("summary/metadata", meta)
        self.save("summary/all-vulnerabilities", dict(metadata=meta, findings=[item]))
        self.save("summary/diff", dict(previous=None, current=stamp))
        self.save("summary/kev-matches", dict(commit=self.sha, matched_count=1, catalog_count=200,
                  unique_cves=1, matches=[item["id"]], status="review"))
        self.save("installed/summary", dict(commit=self.sha, findings=1))
        self.save("installed/review", [dict(item, state="source-fixed")])

    def save(self, name, value):
        p = self.root / (name + ".json")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(value))

    def test_export(self):
        out = summarize(self.root)
        self.assertNotIn("PRIVATE", json.dumps(out))
        self.assertEqual(out["time"], "2027-01-01T08:30:00+09:00")
        self.assertTrue(out["rows"][0]["kev"])
        self.assertEqual(out["rows"][0]["state"], "source-fixed")
        self.assertIsNone(out["delta"])

    def test_stale_commit(self):
        self.save("installed/summary", dict(commit="other"))
        with self.assertRaises(ValueError):
            summarize(self.root)

    def test_missing_report(self):
        (self.root / "summary/kev-matches.json").unlink()
        with self.assertRaises(FileNotFoundError):
            summarize(self.root)

    def test_unknown_state(self):
        self.save("installed/review", [])
        self.save("installed/summary", dict(commit=self.sha, findings=0))
        self.assertEqual(summarize(self.root)["rows"][0]["state"], "review")
