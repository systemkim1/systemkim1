"""Install only verified CPython 3.15.3 stdlib backports in a project image."""
import hashlib
import os
from pathlib import Path
import sys
import sysconfig
import tempfile

FILES = {
    "ssl.py": ("1cdaab9afcc26ea540d12444916421357a1fc55da4ad784cb0cd01352bb09db8",
               "d456e596ad10944fcc15b9b38cb0df89cf714af5ebfbcdd4f3a07aba5ba1e0d5"),
    "http/client.py": ("a7cbea0d057eb87747c590e88cbf8a24e2e35ca3bc26b99b69f21c91a0f1c857",
                       "3fb24aa27018252f986a06f1269b8c8d237d502f6607299efb86d48b136382d5"),
}


# CPython changes under the PSF license included with the target interpreter.
# 5ae6ca4a (ssl) and 095a8c22 (http.client). Apply bottom-up on exact input only.
EDITS = {
    "ssl.py": [
        (1580, 1580, [
            b'                                     check_hostname=ca_certs is not None,\n',
        ]),
        (1568, 1569, [
            b"    If 'ca_certs' is specified, validate the server cert against it and\n",
            b'    check that it matches the hostname.\n',
        ]),
    ],
    "http/client.py": [
        (397, 405, [
            b'        lengths_csv = ",".join(self.headers.get_all("content-length", ()))\n',
            b'        # RFC 9112, section 5.1: optional whitespace (SP / HTAB) around\n',
            b'        # the field value is not part of the value.\n',
            b'        lengths = [v.strip(\' \\t\') for v in lengths_csv.split(",")]\n',
            b'        length = lengths.pop() if lengths else ""\n',
            b'        if self.chunked:\n',
            b'            # NOTE: RFC 2616, S4.4, #3 says we ignore this if tr_enc is "chunked"\n',
            b'            self.length = None\n',
            b'        elif not all(v == length for v in lengths):\n',
            b'            # RFC 9112, section 6.3: An invalid Content-Length is an\n',
            b"            # unrecoverable error unless it's a comma-separated list of all\n",
            b'            # the same value.\n',
            b'            raise HTTPException(f"got conflicting Content-Length values")\n',
            b'        elif _is_legal_content_length(length):\n',
        ]),
    ],
}


def install():
    root = Path(sysconfig.get_path("stdlib")).resolve()
    if not root.is_relative_to(Path(sys.prefix).resolve()) or not (
            (Path(sys.prefix) / "conda-meta").is_dir() or os.environ.get("IMAGE_BUILD") == "1"):
        raise RuntimeError("Use an isolated project prefix")
    if sys.version_info[:3] != (3, 15, 3):
        return
    for name, (original, fixed) in FILES.items():
        path = root / name
        baseline = path.read_bytes()
        current = hashlib.sha256(baseline).hexdigest()
        if current == fixed:
            continue
        if current != original:
            raise RuntimeError(f"Review changed baseline {name}")
        lines = baseline.splitlines(keepends=True)
        for start, end, replacement in EDITS[name]:
            lines[start:end] = replacement
        data = b"".join(lines)
        if hashlib.sha256(data).hexdigest() != fixed:
            raise RuntimeError("Invalid upstream source")
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name, path)
        for cache in (path.parent / "__pycache__").glob(path.stem + ".*.pyc"):
            cache.unlink()


if __name__ == "__main__":
    install()
