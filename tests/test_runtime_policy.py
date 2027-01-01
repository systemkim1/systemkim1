"""Exercise the policy in a disposable interpreter. No external services needed."""
import subprocess
import sys


def test_read_only_dashboard_policy():
    code = """
import sqlite3, sys
from app.server import dashboard_policy, render_dashboard
sys.addaudithook(dashboard_policy)
assert b'<html' in render_dashboard().lower()
for operation in (lambda: sqlite3.connect(':memory:'),
                  lambda: sys.audit('socket.connect', None, None),
                  lambda: sys.audit('subprocess.Popen', None, None, None, None)):
    try:
        operation()
    except PermissionError:
        continue
    raise AssertionError('unexpected permission')
"""
    subprocess.run([sys.executable, "-c", code], check=True)


def test_linux_service_isolation():
    if sys.platform != "linux":
        return
    code = """
import errno, os, socket, sys
from app.server import dashboard_policy
from app.runtime_guard import restrict_server
restrict_server()
with socket.socket() as sock:
    assert sock.connect_ex(("127.0.0.1", 1)) == errno.EPERM
try:
    os.execv("/bin/false", ["false"])
except PermissionError:
    pass
else:
    raise AssertionError("unexpected execution")
sys.addaudithook(dashboard_policy)
try:
    import _sqlite3
except PermissionError:
    pass
else:
    raise AssertionError("unexpected SQLite access")
"""
    subprocess.run([sys.executable, "-c", code], check=True)
