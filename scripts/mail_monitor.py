"""Keep minimal public metadata. No PR text, source, log lines or account details."""
import json
import os
from pathlib import Path
import sys

START = "2026-12-28T13:22:43Z"
ERRORS = {"failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale"}


def collect(old, runs):
    items = {e["key"]: e for e in old}
    for run in runs:
        state = run.get("conclusion")
        finished = run.get("updated_at", "")
        if run.get("status") != "completed" or finished < START:
            continue
        file = run.get("path", "").split("@")[0]
        kind = {"codeql.yml": "codeql", "synopsys-io.yml": "suite"}.get(file.split("/")[-1], "other")
        if state not in ERRORS and not (kind == "codeql" and state == "success"):
            continue
        key = f"{int(run['id'])}-{int(run['run_attempt'])}"
        items[key] = dict(key=key, kind=kind, result=state, time=finished,
                          main=run.get("head_branch") == "main" and run.get("event") != "pull_request")
    return sorted(items.values(), key=lambda r: (r["time"], r["key"]))[-150:]


if __name__ == "__main__":
    root = Path(sys.argv[1])
    queue = root / "events.json"
    pages = json.loads((root / "runs.json").read_text())
    runs = [run for page in pages for run in page["workflow_runs"]]
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    if event.get("workflow_run"):
        runs.append(event["workflow_run"])
    results = collect(json.loads(queue.read_text()), runs)
    queue.write_text(json.dumps(results, indent=2) + "\n")
    print("Indexed runs:", len(runs), "retained events:", len(results))
