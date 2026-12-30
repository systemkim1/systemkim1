import json
from threading import Thread
from urllib.request import urlopen
from http.server import ThreadingHTTPServer
from app import server

def test_dashboard(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "REPORT_DIR", tmp_path)
    with ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as httpd:
        thread = Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{httpd.server_port}"
            with urlopen(base + "/api/health", timeout=5) as r:
                assert json.load(r)["status"] == "ok"
                assert r.headers["Cache-Control"] == "no-store"
                assert r.headers["X-Content-Type-Options"] == "nosniff"
                assert "Python" not in r.headers["Server"]
            with urlopen(base + "/api/kev-matches", timeout=5) as r:
                assert json.load(r)["status"] == "unavailable"
            with urlopen(base + "/", timeout=5) as r:
                body = r.read()
                assert r.status == 200 and b"<html" in body.lower()
                assert b"UNKNOWN" in body and b"PASS" not in body
                assert "frame-ancestors 'none'" in r.headers["Content-Security-Policy"]
        finally:
            httpd.shutdown()
            thread.join(timeout=5)
