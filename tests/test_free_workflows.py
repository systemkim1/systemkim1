"""Detect accidental changes to the current workflow conventions, before merging."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1] / ".github" / "workflows"


def validate(name, text):
    jobs = text.split("\njobs:\n", 1)[1]
    for part in re.split(r"(?m)^  [\w-]+:\s*$", jobs)[1:]:
        if "    if: github.event.repository.visibility == 'public'" not in part or "||" in next(
                row for row in part.splitlines() if row.startswith("    if:")):
            raise ValueError("Require the public repository guard")
        if not re.search(r"(?m)^    (runs-on: ubuntu-latest|uses: \./\.github/workflows/bulletin-service.yml)$", part):
            raise ValueError("Only standard Linux or the local verification workflow")
    for action in re.findall(r"(?m)^\s*-?\s*uses: (\S+)", jobs):
        if not action.startswith("./") and not re.fullmatch(r"[\w./-]+@[a-f0-9]{40}", action):
            raise ValueError("Unpinned action")
    if re.search(r"(?im)^\s*(?:- )?uses: actions/cache@|^\s*cache: (?!false)|^\s*packages: write", jobs):
        raise ValueError("No remote cache upload or package publishing")
    if "actions/upload-artifact@" in jobs and not (
            name == "pages.yml" and jobs.count("actions/upload-artifact@") == 1
            and "name: github-pages" in jobs and re.search(r"(?m)^ +retention-days: 1$", jobs)):
        raise ValueError("Only the one-day Pages bundle is allowed")


class FreeWorkflows(unittest.TestCase):
    def test_workflows(self):
        files = list(ROOT.glob("*.yml")) + list(ROOT.glob("*.yaml"))
        self.assertTrue(files)
        for file in files:
            with self.subTest(name=file.name):
                validate(file.name, file.read_text())

    def test_reject_changes(self):
        job = (ROOT / "python-app.yml").read_text()
        for bad in (job.replace("ubuntu-latest", "large-runner"),
                    job.replace("visibility", "owner"),
                    job + "\n      - uses: actions/cache@v4\n"):
            with self.assertRaises(ValueError):
                validate("python-app.yml", bad)
