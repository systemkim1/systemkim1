#!/usr/bin/env python3
"""Zero-dependency Security Dashboard & JSON API Server."""

from __future__ import annotations

import html
import json
import os
from app.bulletins import payload
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPORT_DIR = Path(os.environ.get("REPORT_DIR", "security-reports"))
PORT = int(os.environ.get("PORT", "8080"))


def read_json(path: Path, default: dict) -> dict:
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"error": str(exc)}


def render_dashboard() -> bytes:
    meta = read_json(REPORT_DIR / "summary/metadata.json", {})
    policy = read_json(REPORT_DIR / "summary/policy.json", {"overall_passed": True, "checks": []})
    diff = read_json(REPORT_DIR / "summary/diff.json", {"new_count": 0, "resolved_count": 0})
    adv = read_json(REPORT_DIR / "advisories/cisa_kev_latest.json", {})
    sc = meta.get("severity_counts") or {}
    rows = "".join(
        f"<tr><td>{html.escape(k)}</td><td style='text-align:right;font-weight:bold'>{int(sc.get(k, 0))}</td></tr>"
        for k in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "NEGLIGIBLE", "INFO", "UNKNOWN")
    )
    body = f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <title>Security Dashboard</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; background: #0f172a; color: #e2e8f0; }}
    .card {{ background: #1e293b; border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ padding: 0.5rem; border-bottom: 1px solid #334155; text-align: left; }}
    a {{ color: #38bdf8; }}
  </style>
</head>
<body>
  <h1>Security Scan Dashboard</h1>
  <div class="card">
    <p><strong>Repository:</strong> {html.escape(str(meta.get("repository", "N/A")))} |
       <strong>Updated:</strong> {html.escape(str(meta.get("generated_at", "N/A")))} |
       <strong>Policy:</strong> {"PASS" if policy.get("overall_passed") else "WARN"}</p>
    <p><strong>Diff:</strong> +{int(diff.get("new_count", 0))} new / -{int(diff.get("resolved_count", 0))} resolved |
       <strong>CISA KEV:</strong> {html.escape(str(adv.get("catalogVersion", "N/A")))} ({html.escape(str(adv.get("count", 0)))} total)</p>
  </div>
  <div class="card">
    <h2>Severity Summary (Total: {int(meta.get("total_findings", 0))})</h2>
    <table><thead><tr><th>Severity</th><th style="text-align:right">Count</th></tr></thead><tbody>{rows}</tbody></table>
  </div>
  <div class="card">
    <h2>JSON API Endpoints</h2>
    <ul>
      <li><a href="/api/health">/api/health</a></li>
      <li><a href="/api/summary">/api/summary</a></li>
      <li><a href="/api/findings">/api/findings</a></li>
      <li><a href="/api/diff">/api/diff</a></li>
      <li><a href="/api/policy">/api/policy</a></li>
      <li><a href="/api/advisories">/api/advisories</a></li>
      <li><a href="/api/bulletins">/api/bulletins</a></li>
      <li><a href="/api/badge">/api/badge</a></li>
    </ul>
  </div>
</body>
</html>"""
    return body.encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        routes = {
            "/api/bulletins": payload,
            "/api/health": lambda: {"status": "ok"},
            "/api/summary": lambda: read_json(REPORT_DIR / "summary/metadata.json", {}),
            "/api/findings": lambda: read_json(REPORT_DIR / "summary/all-vulnerabilities.json", {"findings": []}),
            "/api/diff": lambda: read_json(REPORT_DIR / "summary/diff.json", {}),
            "/api/policy": lambda: read_json(REPORT_DIR / "summary/policy.json", {}),
            "/api/advisories": lambda: read_json(REPORT_DIR / "advisories/cisa_kev_latest.json", {}),
            "/api/badge": lambda: read_json(REPORT_DIR / "summary/badge.json", {}),
        }
        if self.path == "/" or self.path.startswith("/?"):
            raw = render_dashboard()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        if self.path in routes:
            self._send_json(routes[self.path]())
            return
        self._send_json({"error": "not_found"}, status=404)

    def log_message(self, fmt: str, *args) -> None:
        # Request lines can contain private URLs and credentials.
        return


def dashboard_policy(event: str, args: tuple) -> None:
    """The read-only HTTP process never needs SQL, outbound clients or child processes."""
    if event == "import" and args and args[0] in ("sqlite3", "_sqlite3"):
        raise PermissionError("SQLite is disabled for the dashboard")
    if event in {"sqlite3.connect", "socket.connect", "subprocess.Popen", "os.system",
                 "os.exec", "os.posix_spawn", "http.client.connect"}:
        raise PermissionError("Operation outside dashboard policy: " + event)


def main() -> int:
    import sys
    sys.addaudithook(dashboard_policy)
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    if sys.platform == "linux" or os.environ.get("DASHBOARD_SECCOMP") == "1":
        from app.runtime_guard import restrict_server
        restrict_server()
    print(f"[OK] Security Dashboard listening on http://0.0.0.0:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
