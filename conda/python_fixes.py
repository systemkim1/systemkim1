"""Install only verified CPython 3.15.3 stdlib backports in a project image."""
import hashlib
import os
from pathlib import Path
import sys
import sysconfig
import tempfile
import urllib.request

FILES = {
    "ssl.py": ("1cdaab9afcc26ea540d12444916421357a1fc55da4ad784cb0cd01352bb09db8",
               "d456e596ad10944fcc15b9b38cb0df89cf714af5ebfbcdd4f3a07aba5ba1e0d5"),
    "http/client.py": ("a7cbea0d057eb87747c590e88cbf8a24e2e35ca3bc26b99b69f21c91a0f1c857",
                       "3fb24aa27018252f986a06f1269b8c8d237d502f6607299efb86d48b136382d5"),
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
        current = hashlib.sha256(path.read_bytes()).hexdigest()
        if current == fixed:
            continue
        if current != original:
            raise RuntimeError(f"Review changed baseline {name}")
        if name == "ssl.py":
            response = urllib.request.urlopen(
                "https://raw.githubusercontent.com/python/cpython/5ae6ca4a8d4e44c6b82c95d559e80c3b52f939b6/Lib/ssl.py",
                timeout=40)
        elif name == "http/client.py":
            response = urllib.request.urlopen(
                "https://raw.githubusercontent.com/python/cpython/095a8c223edea836e093e11c96bbc324a8e73ad8/Lib/http/client.py",
                timeout=40)
        else:
            raise RuntimeError("Unexpected module")
        with response:
            data = response.read(1024 * 1024)
        if hashlib.sha256(data).hexdigest() != fixed:
            raise RuntimeError("Invalid upstream source")
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name, path)
        for cache in (path.parent / "__pycache__").glob(path.stem + ".*.pyc"):
            cache.unlink()


if __name__ == "__main__":
    install()
