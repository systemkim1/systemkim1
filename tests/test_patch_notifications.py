import json

from scripts.patch_notifications import TRACK, outcome


def test_delivery_queue(tmp_path):
    env = dict(GITHUB_RUN_ID="31", GITHUB_RUN_ATTEMPT="2", GITHUB_SHA="source",
               PUBLISHED="published", SCAN_RESULT="failure", LOCK_RESULT="skipped")
    failed = outcome(env, tmp_path)
    assert failed["result"] == "check_failed" and failed["packages"] is None
    assert failed["key"] == "31-2"
    env.update(SCAN_RESULT="success", LOCK_RESULT="success")
    summary = tmp_path / "summary.json"
    summary.write_text('{"commit":"previous"}')
    assert outcome(env, tmp_path)["result"] == "stale_report"
    summary.write_text('{"commit":"source"}')
    (tmp_path / "review.json").write_text('[]')
    pins = {name: ["1", "a"] for name in TRACK}
    plan = tmp_path / "patch-plan.json"
    plan.write_text(json.dumps(dict(before=pins, after=pins)))
    result = outcome(env, tmp_path)
    assert result["result"] == "unchanged"
    assert sum(len(v["states"]) for v in result["packages"].values()) == 10
    plan.write_text(json.dumps(dict(before=pins, after=dict(pins, python=["1", "b"]))))
    assert outcome(env, tmp_path)["result"] == "updated"
    env.update(LOCK_RESULT="failure")
    assert outcome(env, tmp_path)["result"] == "lock_sync_failed"
