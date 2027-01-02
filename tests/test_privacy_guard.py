import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.privacy_guard import findings


class PrivacyGuard(unittest.TestCase):
    def test_rules(self):
        for name, sample, expected in [
            ("note.md", "010-" + "0000-0000", "mobile"),
            ("note.md", "990101-" + "1234567", "resident-ID"),
            ("report.json", "맞춤 " + "추천 기준", "personal-profile"),
            ("app.py", "client_secret = " + repr("test-value"), "embedded-password"),
            ("app.py", "verify=" + "False", "disabled-TLS"),
            ("app.py", "AES." + "MODE_ECB", "unsafe-cipher"),
            ("notes", "ghp_" + "x" * 36, "access-token"),
            ("config.key", "", "sensitive-file"),
            ("notes", "-----BEGIN " + "PRIVATE KEY-----", "private-key"),
            (".github/workflows/test.yml", "permissions: write-all", "excessive-access"),
            (".github/workflows/test.yml", "- uses: actions/checkout@v4", "unpinned-action"),
            (".github/workflows/test.yml", "  pull_request_target:", "privileged-trigger"),
        ]:
            with self.subTest(rule=expected):
                self.assertIn(expected, [key for key, _ in findings(name, sample)])

    def test_noreply_and_public_listings(self):
        sample = "123+user@users.noreply.github.com\n경력 3년 이상 | 서울 | 정규직"
        self.assertEqual(list(findings("jobs.md", sample)), [])
        self.assertEqual(list(findings("report.json", r"\u003cnoreply@github.com\u003e")), [])

    def test_ci_rejects_without_printing_value_or_path(self):
        script = Path(__file__).resolve().parents[1] / "scripts/privacy_guard.py"
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run(["git", "init", "-q"], cwd=folder, check=True)
            value = "private-user" + "@test.invalid"
            (Path(folder) / "sensitive-name.txt").write_text(value)
            subprocess.run(["git", "add", "."], cwd=folder, check=True)
            result = subprocess.run(
                [sys.executable, "-I", str(script)], cwd=folder,
                env={**os.environ, "GITHUB_ACTIONS": "true"},
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("email | file #1 | line 1", result.stdout)
            self.assertNotIn(value, result.stdout + result.stderr)
            self.assertNotIn("sensitive-name", result.stdout + result.stderr)
