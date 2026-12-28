"""Minimal public patch status queue. No log text, secrets or recipient data."""
import datetime as dt
import json
import os
from pathlib import Path
import sys

TRACK = {"python": ("147483", "19552"),
         "libsqlite": ("154740", "154739", "154742", "154741", "152923"),
         "ld_impl_linux-64": ("3441", "3442", "4647")}


def outcome(env, folder):
    item = dict(key=env["GITHUB_RUN_ID"] + "-" + env["GITHUB_RUN_ATTEMPT"],
                source=env["GITHUB_SHA"], published=env.get("PUBLISHED") or None,
                scan=env["SCAN_RESULT"], locks=env["LOCK_RESULT"],
                time=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
    if item["scan"] != "success" or not item["published"]:
        return dict(item, result="check_failed", packages=None)
    summary = json.loads((folder / "summary.json").read_text())
    if summary["commit"] != item["source"]:
        return dict(item, result="stale_report", packages=None)
    plan = json.loads((folder / "patch-plan.json").read_text())
    findings = json.loads((folder / "review.json").read_text())
    flags = {(r["package"], r["id"]): r["state"] for r in findings}
    packages = {}
    for name, ids in TRACK.items():
        states = {"CVE-2026-" + n: flags.get((name, "CVE-2026-" + n), "not_detected") for n in ids}
        packages[name] = dict(before=plan["before"][name], after=plan["after"][name], states=states)
    changed = any(p["before"] != p["after"] for p in packages.values())
    status = "updated" if changed else "unchanged"
    if item["locks"] != "success":
        status = "lock_sync_failed"
    return dict(item, result=status, packages=packages, counts=counts(packages))


def counts(packages):
    states = [state for pkg in packages.values() for state in pkg["states"].values()]
    fixed = states.count("source-fixed")
    return dict(tracked=len(states), source_fixed=fixed, needs_confirmation=len(states)-fixed,
                by_package={k: list(v["states"].values()).count("source-fixed") for k, v in packages.items()})


def changes(report):
    if not report.get("previous"):
        return {"baseline": True}

    def counts(rows):
        result = {}
        for row in rows:
            level = row.get("severity", "UNKNOWN")
            if level not in {"CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO", "NEGLIGIBLE"}:
                level = "UNKNOWN"
            result[level] = result.get(level, 0) + 1
        return result

    return dict(baseline=False, new=int(report["new_count"]), no_longer_detected=int(report["resolved_count"]),
                new_sample=counts(report["new"]), removed_sample=counts(report["resolved"]))


def main(path):
    records = json.loads(path.read_text())
    try:
        item = outcome(os.environ, Path("security-reports/installed"))
    except (OSError, ValueError, KeyError, TypeError):
        item = outcome(dict(os.environ, SCAN_RESULT="report_error"), None)
    if item["packages"] is not None:
        try:
            item["changes"] = changes(json.loads(Path("security-reports/summary/diff.json").read_text()))
        except (OSError, ValueError, KeyError, TypeError):
            item["changes"] = {"unavailable": True}
    records = [r for r in records if r["key"] != item["key"]]
    path.write_text(json.dumps(records[-29:] + [item], indent=2) + "\n")
    print("Patch outcome", item["key"], item["result"])
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as stream:
        print("Gmail delivery queue ·", item["key"], item["result"], file=stream)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
