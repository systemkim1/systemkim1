"""Scan tracked working-tree files locally or the checked-out snapshot in Actions."""
import os
from pathlib import Path
import re
import subprocess
import sys

# Bound email fields to avoid expensive matching on long machine-generated lines.
RULES = {
    "email": r"(?i)(?<![a-z0-9_.%+-])[a-z0-9_.%+-]{1,64}@(?!users\.noreply\.github\.com\b|example\.(?:org|com|net|invalid)\b)[a-z0-9.-]{1,190}\.[a-z]{2,24}\b",
    "mobile": r"(?<!\w)(?:0|\+82[ .-]?)1[016789][ .-]?\d{3,4}[ .-]?\d{4}(?!\w)",
    "resident-ID": r"(?<!\w)\d{2}(?:0[1-9]|1[012])(?:0[1-9]|[12]\d|3[01])[- ]?[1-8]\d{6}(?!\w)",
    "personal-profile": r"맞춤\s*추천\s*기준|추천\s*출처\s*/\s*적합\s*사유|개인\s*맞춤\s*추천\s*공고|(?:희망연봉|생년월일|집주소|재직기간)\s*[:：]\s*\S",
    "private-key": r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----",
    "access-token": r"(?:gh[pousr]_|github_pat_|glpat-|sk-proj-)[\w-]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}",
    "embedded-password": r'''(?i)\b(?:password|passwd|api_key|client_secret)\s*[:=]\s*["'][^"'\s$`{}]{8,}["']''',
}
CHECKS = {name: re.compile(pattern) for name, pattern in RULES.items()}
WORKFLOW = {
    "privileged-trigger": re.compile(r"""^\s*['"]?pull_request_target['"]?\s*:"""),
    "excessive-access": re.compile(r"""^\s*permissions:\s*['"]?write-all\b"""),
    "unpinned-action": re.compile(r"""^\s*(?:-\s*)?uses:\s*['"]?(?!\./)[\w.-]+/[\w./-]+@(?![a-fA-F0-9]{40}['"]?(?:\s|$))"""),
}
TLS = re.compile(r"(?i)\bverify\s*=\s*False\b|ssl\.CERT_NONE\b|\bcurl\b[^\n]*\s--insecure\b")


def findings(path, text):
    if re.search(r"(^|/)(?:\.env(?:\.local|\.production)?|id_rsa|id_ed25519|[^/]+\.(?:p12|pfx|key))$", path, re.I):
        yield "sensitive-file", 0
    rules = CHECKS.copy()
    if path.startswith(".github/workflows/") and path.endswith((".yaml", ".yml")):
        rules.update(WORKFLOW)
    if path.endswith((".py", ".sh", ".yaml", ".yml")):
        rules["disabled-TLS"] = TLS
    if path.endswith((".py", ".js", ".cjs", ".ts")):
        rules["unsafe-cipher"] = re.compile(
            r"(?i)\bAES\.MODE_ECB\b|\bmodes\.ECB\(|\b(?:DES|ARC4)\.new\(|aes-\d+-ecb\b"
        )
    for number, line in enumerate(text.splitlines(), 1):
        for label, pattern in rules.items():
            if label == "email":
                if "@" not in line:
                    continue
                if any(m.group().lower() != "noreply@github.com" for m in pattern.finditer(line.replace(r"\u003c", "<"))):
                    yield label, number
            elif pattern.search(line):
                yield label, number


def main():
    entries = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")[:-1]
    problems = scanned = skipped = 0
    for index, raw in enumerate(entries, 1):
        name = os.fsdecode(raw)
        path = Path(name)
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 10_000_000:
            matches = [("unsupported-file", 0)]
        else:
            data = path.read_bytes()
            if data.startswith((b"%PDF", b"PK\x03\x04")) or path.suffix == ".pyc":
                skipped += 1
                data = b""
            else:
                scanned += 1
            matches = findings(name, data.decode("utf-8", errors="replace"))
        for label, number in matches:
            problems += 1
            if problems <= 30:
                # Never echo arbitrary Git paths, source lines or matching values in CI.
                source = f"file #{index}" if os.getenv("GITHUB_ACTIONS") else ascii(name)
                print(f"{label} | {source} | line {number}")
    print(f"Text files: {scanned}, binary bodies skipped: {skipped}, findings: {problems}")
    if problems:
        print("Run python3 -I scripts/privacy_guard.py locally to locate files.")
    return int(problems > 0 or scanned == 0)


if __name__ == "__main__":
    sys.exit(main())
