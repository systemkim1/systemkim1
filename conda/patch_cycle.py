"""Resolve stable conda-forge linux-64 updates in an ephemeral prefix."""
import hashlib
import json
from pathlib import Path
import re
import sys

BOUNDS = {"python": ("3.15.3", "3.16.0a0"), "libsqlite": ("3.55.0", "4.0.0a0"),
          "ld_impl_linux-64": ("2.46.1", "3.0.0a0")}
FILES = ("environment.yml", "Dockerfile")


def version(value):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,3}", value):
        raise ValueError("Not a stable version")
    return tuple(map(int, value.split(".")))


def pins(source):
    found = {}
    for name, (floor, ceiling) in BOUNDS.items():
        (v, build), = re.findall(rf"^  - {re.escape(name)}=([0-9.]+)=([a-zA-Z0-9_]+)$", source, re.M)
        if not version(floor) <= version(v) < version(ceiling[:-2]):
            raise ValueError("Pin outside approved release series")
        found[name] = (v, build)
    return found


def relax(source):
    for name, (v, build) in pins(source).items():
        target = f"{name}>={v},<{BOUNDS[name][1]}"
        if name == "python":
            target += " *_cp315"
        if name == "ld_impl_linux-64":
            target += " bootstrap_*"
        source = source.replace(f"{name}={v}={build}", target)
    return source


def select(source, docker, records):
    current = pins(source)
    for name, (old, build) in current.items():
        row = records[name]
        v, b = row["version"], row["build"]
        if not row["url"].startswith("https://conda.anaconda.org/conda-forge/linux-64/"):
            raise ValueError("Unapproved package source")
        if version(v) < version(old) or not re.fullmatch("[a-zA-Z0-9_]+", b):
            raise ValueError("Invalid candidate")
        if name == "python":
            if not b.endswith("_cp315") or not docker.startswith(f"FROM python:{old}-slim\n"):
                raise ValueError("Unexpected ABI or Docker base")
            docker = docker.replace(f"FROM python:{old}-slim", f"FROM python:{v}-slim", 1)
        if old == v and build != b:
            previous = int(re.search(r"_(\d+)(?:_cp315)?$", build)[1])
            if row["build_number"] <= previous or (name == "ld_impl_linux-64" and
                                                   b.split("_")[0] != build.split("_")[0]):
                raise ValueError("Unexpected build transition")
        source = source.replace(f"{name}={old}={build}", f"{name}={v}={b}")
    pins(source)
    return source, docker


def fingerprint():
    return {name: hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in FILES}


def main():
    cmd, target = sys.argv[1:]
    target = Path(target)
    if cmd == "prepare":
        target.write_text(relax(Path(FILES[0]).read_text()))
    elif cmd == "resolve":
        records = {}
        for p in (Path(sys.prefix) / "conda-meta").glob("*.json"):
            obj = json.loads(p.read_text())
            records[obj["name"]] = obj
        src, docker = (Path(f).read_text() for f in FILES)
        updated = select(src, docker, records)
        for f, value in zip(FILES, updated):
            Path(f).write_text(value)
        result = dict(before=pins(src), after=pins(updated[0]), files=fingerprint())
        target.write_text(json.dumps(result, indent=2) + "\n")
        print("Resolved release builds", result)
    elif cmd == "verify":
        if json.loads(target.read_text())["files"] != fingerprint():
            raise RuntimeError("Candidate changed during tests")
    else:
        raise ValueError(cmd)


if __name__ == "__main__":
    main()
