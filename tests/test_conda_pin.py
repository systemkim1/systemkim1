"""A version-only update must not discard a reviewed downstream patch."""
from pathlib import Path


def test_reviewed_zlib_build():
    manifest = Path(__file__).resolve().parents[1] / "environment.yml"
    entries = [line.strip().split("#", 1)[0].strip() for line in manifest.read_text().splitlines()]
    pins = [line for line in entries if line.startswith("- libzlib")]
    assert pins == ["- libzlib=1.3.2=hc0fcb76_4"], (
        "Verify the replacement for CVE-2026-85091 and update conda/review_matches.py "
        "and this regression test together. Keep a reviewed build pin."
    )
