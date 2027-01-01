import json
from pathlib import Path
from app.bulletins import payload, publish


def test_public_catalog(tmp_path, monkeypatch):
    data = payload()
    assert {p["key"] for p in data["products"]} == {"paper", "mongo", "mail", "webmin"}
    ids = [key for p in data["products"] for key in p["issues"]]
    assert len(set(ids)) == len(ids) == 6
    layout = Path("scripts/bulletin.html").read_bytes()
    monkeypatch.chdir(tmp_path)
    Path("site/security").mkdir(parents=True)
    Path("scripts").mkdir()
    Path("scripts/bulletin.html").write_bytes(layout)
    publish()
    assert json.loads(Path("site/security/index.json").read_bytes()) == data
    page = Path("site/security/index.html").read_text(encoding="utf-8")
    assert all(key in page for key in ids)
    assert all(p["source"].startswith("https://") for p in data["products"])
