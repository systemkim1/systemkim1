import pytest
from scripts.kev_matches import compare

FIRST = "CVE-2020-15175"
SECOND = "CVE-2026-161211"
CATALOG = dict(ids=[FIRST, SECOND], count=2, version="test")
REPORT = dict(metadata=dict(sha="current", total_findings=3),
              findings=[dict(id=FIRST), dict(id=FIRST), dict(id="other-rule")])


def test_match_includes_old_records_and_deduplicates():
    result = compare(CATALOG, REPORT, "current")
    assert result["matches"] == [FIRST]
    assert result["unique_cves"] == 1
    assert compare(dict(CATALOG, ids=[SECOND], count=1), REPORT, "current")["status"] == "no_match"


def test_match_rejects_bad_evidence():
    for catalog in (dict(CATALOG, count=3), dict(CATALOG, ids=[FIRST, FIRST]), dict(CATALOG, ids=[], count=0)):
        with pytest.raises(ValueError):
            compare(catalog, REPORT, "current")
    with pytest.raises(ValueError):
        compare(CATALOG, REPORT, "old")
