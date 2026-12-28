from scripts.mail_monitor import collect
from scripts.patch_notifications import changes


def test_attempts_and_redaction():
    run = dict(status="completed", updated_at="2026-12-29T01:00:00Z", id=123, run_attempt=1,
               path=".github/workflows/other.yml", display_title="UNTRUSTED", conclusion="failure")
    events = collect([], [run, run, dict(run, run_attempt=2, conclusion="timed_out")])
    assert len(events) == 2 and "UNTRUSTED" not in str(events)
    assert collect(events, [dict(run, conclusion="success")]) == events
    assert collect([], [dict(run, status="in_progress")]) == []
    assert collect([], [dict(run, path="codeql.yml", conclusion="success")])[0]["kind"] == "codeql"


def test_changes_are_separate_and_bounded():
    assert changes({"previous": None}) == {"baseline": True}
    diff = changes(dict(previous="old", new_count=101, resolved_count=1,
                        new=[dict(severity="HIGH", title="UNTRUSTED")],
                        resolved=[dict(severity="LOW")]))
    assert diff["new"] == 101 and diff["no_longer_detected"] == 1
    assert diff["new_sample"] == {"HIGH": 1} and "UNTRUSTED" not in str(diff)
