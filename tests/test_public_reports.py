import json
from pathlib import Path
import subprocess
import sys

from scripts.aggregate_security_reports import parse_gitleaks, parse_trivy, write_outputs


def test_publication_boundary(tmp_path):
    marker = "PRIVATE_TEST_MARKER"
    row = dict(Secret=marker, Description=marker, File=marker, RuleID=marker,
               Title=marker, Category=marker, Match=marker, StartLine=marker)
    items = parse_gitleaks([row]) + parse_trivy({"Results": [{"Target": marker, "Secrets": [row]}]})
    assert len(items) == 2
    folder = tmp_path / "summary"
    meta = dict(repository="test", sha="test", ref="test", generated_at="test",
                timestamp_slug="test", run_url="")
    write_outputs(2, items, tmp_path, folder, tmp_path / "latest", tmp_path / "archive", meta)
    result = subprocess.run([sys.executable, "scripts/check_secrets_policy.py", "--summary-dir", str(folder)],
                            capture_output=True, text=True)
    assert result.returncode == 1
    assert not json.loads((folder / "policy.json").read_text())["overall_passed"]
    assert marker not in result.stdout + result.stderr
    assert all(marker not in p.read_text() for p in Path(tmp_path).rglob("*") if p.is_file())
