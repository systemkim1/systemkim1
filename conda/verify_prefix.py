"""Validate the Linux prefix, including packages without upstream CPEs."""
import json
import os
import platform
from pathlib import Path
import sqlite3
import ssl
import subprocess
import sys
import sysconfig
import zoneinfo


def verify(py, packages, output):
    records = {p["name"]: p for p in packages}
    prefix = Path(sys.prefix)
    if platform.machine() != "x86_64" or sys.platform != "linux":
        raise RuntimeError("Review must be repeated outside Linux x86-64")
    if {"mcp", "wcmatch", "semgrep"} & set(py):
        raise RuntimeError("Unexpected scanner frontend in the dashboard environment")
    runtime = platform.python_version()
    if runtime != records["python"]["version"] or sys.version_info[:3] < (3, 15, 3):
        raise RuntimeError("Unexpected Python version")
    review = {}
    for name in ("cpython", "libpython", "python-gil", "python_abi"):
        rec = records.get(name)
        if rec and rec["version"] not in {runtime, ".".join(runtime.split(".")[:2])}:
            raise RuntimeError(f"Runtime metadata mismatch: {name}")
        review[name] = "matches CPython " + runtime if rec else "not installed"
    if sysconfig.get_config_var("Py_GIL_DISABLED"):
        raise RuntimeError("Unexpected free-threaded runtime")
    for name in ("exceptiongroup", "tomli"):
        v = py.get(name)
        if name in records and records[name]["version"] != v:
            raise RuntimeError(f"Conda/Python disagreement: {name}")
        review[name] = "Trivy Python inventory " + v if v else "not installed"
    for name in ("_openmp_mutex", "_python_abi3_support"):
        review[name] = "not installed"
        if name in records:
            meta = next(p for p in (prefix / "conda-meta").glob("*.json")
                        if json.loads(p.read_text())["name"] == name)
            entries = json.loads(meta.read_text()).get("files", [])
            review[name] = {"files": entries, "type": "compatibility or solver metadata"}
    if "_openmp_mutex" in records and "libgomp" not in records:
        raise RuntimeError("Unexpected Linux OpenMP runtime")
    ca = prefix / "ssl/cacert.pem"
    if not ca.is_file():
        ca = prefix / "ssl/cert.pem"
    roots = ssl.create_default_context(cafile=str(ca)).cert_store_stats()["x509_ca"]
    if not roots:
        raise RuntimeError("Empty Conda trust store")
    review["ca-certificates"] = {"version": records["ca-certificates"]["version"], "ca_count": roots}
    with (prefix / "share/zoneinfo/Asia/Seoul").open("rb") as fh:
        zoneinfo.ZoneInfo.from_file(fh)
    review["tzdata"] = {"version": records["tzdata"]["version"], "readable_zone": "Asia/Seoul"}
    tools = {key: (prefix / "bin" / key).exists() for key in ("login", "mount", "readelf")}
    # Also detect prefixed executables and libraries outside the primary bin directory.
    for name in tools:
        tools[name] |= any(p.is_file() and (p.name == name or p.name.endswith("-" + name))
                           for p in prefix.rglob("*" + name))
    tools["libmount"] = any(p.is_file() for p in prefix.rglob("libmount.so*"))
    bfd = sorted(str(p.relative_to(prefix)) for p in prefix.rglob("libbfd*") if p.is_file())
    linker = next(iter(sorted((prefix / "bin").glob("*-ld"))), prefix / "bin/ld")
    formats = subprocess.check_output([str(linker), "-V"], text=True, stderr=subprocess.STDOUT) if linker.is_file() else None
    targets = []
    if formats:
        help_text = subprocess.check_output([str(linker), "--help"], text=True,
                                            env=dict(os.environ, LC_ALL="C"))
        for line in help_text.splitlines():
            if "supported targets:" in line:
                targets.extend(line.split("supported targets:", 1)[1].split())
    with sqlite3.connect(":memory:") as db:
        fts = db.execute("select sqlite_compileoption_used('ENABLE_FTS5')").fetchone()[0]
    source = {}
    if (prefix / ".dashboard-sqlite.sha256").exists() or os.getenv("GITHUB_ACTIONS"):
        from verify_fixes import verify as verify_sources
        source = verify_sources()
    evidence = dict(source_builds=source, architecture=platform.machine(), python=runtime, review=review, tools=tools,
                    bfd_libraries=bfd, ld_targets=targets, ld_emulations=formats, sqlite=sqlite3.sqlite_version, fts5=bool(fts))
    (output / "component-checks.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print("Reviewed compatibility packages and components:", json.dumps(evidence))
