from scripts.patch_notifications import counts
from conda.review_matches import classify


def test_old_version_without_proof_is_not_fixed():
    item = dict(package="libsqlite", installed_version="3.55.0", id="CVE-2026-154740", tool="grype-upstream")
    records = {"libsqlite": {"version": "3.55.0"}}
    checks = dict(architecture="x86_64", sqlite="3.55.0", fts5=True)
    assert classify(item, records, checks)[0] == "open"
    checks["source_builds"] = {"fts5": "verified"}
    assert classify(item, records, checks)[0] == "source-fixed"


def test_mail_counts_are_not_scanner_counts():
    result = counts({"python": {"states": {"a": "source-fixed", "b": "not_detected"}}})
    assert result == dict(tracked=2, source_fixed=1, needs_confirmation=1, by_package={"python": 1})
