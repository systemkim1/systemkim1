"""Export only reviewed, public aggregate fields for the Pages report."""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

STATES = {"source-fixed", "backport", "outside-range", "outside-scope"}
LEVELS = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "NEGLIGIBLE", "INFO", "UNKNOWN")
KST = timezone(timedelta(hours=9))


def load(path):
    return json.loads(path.read_bytes())


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Invalid count")
    return value


def stamp(meta):
    dt = datetime.fromisoformat(meta["generated_at"].replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.astimezone(timezone.utc).strftime("%Y-%m-%d_%H%M%S") != meta["timestamp_slug"]:
        raise ValueError("Invalid timestamp")
    return dt.astimezone(KST).isoformat(timespec="seconds")


def summarize(root):
    summary = root / "summary"
    meta = load(summary / "metadata.json")
    report = load(summary / "all-vulnerabilities.json")
    sha = meta["sha"]
    run = re.fullmatch(r"https://github\.com/systemkim1/systemkim1/actions/runs/([0-9]+)", meta["run_url"])
    if not run or not re.fullmatch("[0-9a-f]{40}", sha) or meta != report["metadata"]:
        raise ValueError("Inconsistent scan provenance")
    total = count(meta["total_findings"])
    findings = report["findings"]
    if len(findings) != total:
        raise ValueError("Incomplete report")
    kev = load(summary / "kev-matches.json")
    installed = load(root / "installed/summary.json")
    if kev["commit"] != sha or installed["commit"] != sha:
        raise ValueError("Different source commits")
    matches = set(kev["matches"])
    ids = {f["id"] for f in findings if re.fullmatch("CVE-[0-9]{4}-[0-9]{4,19}", f["id"])}
    if (not matches <= ids or count(kev["matched_count"]) != len(matches)
            or count(kev["unique_cves"]) != len(ids) or not count(kev["catalog_count"])
            or kev["status"] != ("review" if matches else "no_match")):
        raise ValueError("Invalid KEV results")
    def key(row):
        return tuple(row.get(k) for k in ("tool", "id", "package", "installed_version"))
    reviews = load(root / "installed/review.json")
    if len(reviews) != count(installed["findings"]):
        raise ValueError("Incomplete review")
    decisions = {}
    for r in reviews:
        if key(r) in decisions and decisions[key(r)] != r["state"]:
            raise ValueError("Conflicting review")
        decisions[key(r)] = r["state"]
    rows = []
    for f in findings:
        state = decisions.get(key(f))
        cve = f["id"] if f["id"] in ids else None
        pkg = f.get("package") or ""
        rows.append(dict(cve=cve, package=pkg if re.fullmatch(r"[a-zA-Z0-9._+-]{1,80}", pkg) else None,
                         severity=f["severity"] if f["severity"] in LEVELS else "UNKNOWN",
                         state=state if state in STATES else "review", kev=cve in matches))
    rows.sort(key=lambda r: (not r["kev"], r["state"] != "review", LEVELS.index(r["severity"])))
    diff = load(summary / "diff.json")
    delta = None
    if diff.get("previous") and diff["current"] == meta["timestamp_slug"]:
        if count(diff["new_count"]) == len(diff["new"]) and count(diff["resolved_count"]) == len(diff["resolved"]):
            delta = dict(added=diff["new_count"], absent=diff["resolved_count"])
    history = []
    for path in sorted((root / "archive").glob("*/metadata.json"), reverse=True):
        if path.parent.name >= meta["timestamp_slug"]:
            continue
        try:
            prev = load(path)
            if prev["timestamp_slug"] == path.parent.name and prev["repository"] == meta["repository"] and prev["ref"] == meta["ref"]:
                history.append(dict(time=stamp(prev), total=count(prev["total_findings"])))
        except (OSError, ValueError, TypeError, KeyError):
            continue
        if len(history) == 6:
            break
    history.reverse()
    history.append(dict(time=stamp(meta), total=total))
    return dict(time=stamp(meta), commit=sha, run=run[1], total=total, delta=delta,
                kev_count=len(matches), catalog=kev["catalog_count"], unique=len(ids), rows=rows, history=history)


if __name__ == "__main__":
    data = summarize(Path("security-reports"))
    Path("site/security/report/summary.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print("Verified report for", data["run"], data["time"])
