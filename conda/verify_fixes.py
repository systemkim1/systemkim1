"""Verify loaded code and functional checks inside the target process."""
import hashlib
import http.client
import json
from pathlib import Path
import sqlite3
import ssl
import subprocess
import sys
import zlib


def check_zlib(prefix, mappings):
    # conda-forge/linux-64 libzlib-1.3.2-hc0fcb76_4, info/paths.json
    library = (prefix / "lib/libz.so.1").resolve(strict=True)
    if not library.is_relative_to(prefix) or not any(
            line.endswith(" " + str(library)) for line in mappings):
        raise RuntimeError("Expected the project zlib mapping")
    digest = hashlib.sha256(library.read_bytes()).hexdigest()
    if (digest != "46f68fad1dce0f9b962acab3c40124d3d5c70693b2b0a520efe2bbad97d30f2e"
            or zlib.ZLIB_RUNTIME_VERSION != "1.3.2"
            or zlib.decompress(zlib.compress(b"dashboard")) != b"dashboard"):
        raise RuntimeError("Unverified libzlib backport")
    return digest


def verify():
    prefix = Path(sys.prefix).resolve()
    evidence = {"libzlib": check_zlib(prefix, Path("/proc/self/maps").read_text().splitlines())}
    if sys.version_info[:3] == (3, 15, 3):
        for mod, digest in ((ssl, "d456e596ad10944fcc15b9b38cb0df89cf714af5ebfbcdd4f3a07aba5ba1e0d5"),
                            (http.client, "3fb24aa27018252f986a06f1269b8c8d237d502f6607299efb86d48b136382d5")):
            if (not Path(mod.__file__).resolve().is_relative_to(prefix)
                    or hashlib.sha256(Path(mod.__file__).read_bytes()).hexdigest() != digest):
                raise RuntimeError(f"Unexpected module {mod.__name__}")
            evidence[mod.__name__] = digest
    if sqlite3.sqlite_version == "3.55.0":
        so = (prefix / "lib/libsqlite3.so.0").resolve()
        actual = hashlib.sha256(so.read_bytes()).hexdigest()
        if actual != (prefix / ".dashboard-sqlite.sha256").read_text().strip() or not any(
                line.endswith(" " + str(so)) for line in Path("/proc/self/maps").read_text().splitlines()):
            raise RuntimeError("Loaded SQLite does not match local backport")
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE VIRTUAL TABLE docs USING fts5(body, prefix='2 3')")
            db.execute("INSERT INTO docs VALUES ('dashboard security')")
            if db.execute("SELECT count(*) FROM docs WHERE docs MATCH 'sec*'").fetchone() != (1,):
                raise RuntimeError("FTS5 test failed")
            db.execute("INSERT INTO docs(docs) VALUES ('integrity-check')")
        evidence["fts5"] = actual
    if list((prefix / "conda-meta").glob("ld_impl_linux-64-2.46.1-*.json")):
        files = [p for p in (prefix / "bin").iterdir()
                 if p.name in {"ld", "ld.bfd"} or p.name.endswith(("-ld", "-ld.bfd"))]
        digest = (prefix / ".dashboard-ld.sha256").read_text().strip()
        if not files or any(hashlib.sha256(p.read_bytes()).hexdigest() != digest for p in files):
            raise RuntimeError("Unverified GNU linker")
        banner = subprocess.check_output([str(files[0]), "--version"], text=True).splitlines()[0]
        if banner.split()[-1].split(".")[:2] != ["2", "47"]:
            raise RuntimeError("Wrong GNU linker")
        evidence.update(linker=banner, ld=digest)
    return evidence


if __name__ == "__main__":
    print("Verified source builds", json.dumps(verify()))
