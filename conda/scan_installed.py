"""Audit the active project prefix, not Miniforge base or the runner OS."""
from importlib import metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

# Upstream identities are best-effort. Conda builds can carry backports.
PRODUCTS = {
    "python": "python:python", "openssl": "openssl:openssl",
    "libexpat": "libexpat:expat", "libsqlite": "sqlite:sqlite",
    "libffi": "libffi:libffi", "libzlib": "zlib:zlib", "zlib": "zlib:zlib",
    "liblzma": "tukaani:xz", "bzip2": "bzip:bzip2", "zstd": "facebook:zstandard",
    "ncurses": "gnu:ncurses", "readline": "gnu:readline", "libxcrypt": "libxcrypt_project:libxcrypt",
    "yaml": "pyyaml:libyaml", "tk": "tcl:tk", "libnsl": "thkukuk:libnsl",
    "libuuid": "kernel:util-linux", "libgcc": "gnu:gcc", "libgomp": "gnu:gcc",
    "ld_impl_linux-64": "gnu:binutils",
}


def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def inventory():
    py = {norm(d.metadata["Name"]): d.version for d in metadata.distributions()}
    packages = []
    for f in sorted((Path(sys.prefix) / "conda-meta").glob("*.json")):
        rec = json.loads(f.read_text())
        name, version = rec["name"], rec["version"]
        if any("/site-packages/" in x and ".dist-info/" in x for x in rec.get("files", [])) and py.get(norm(name)) == version:
            route = "python"
        elif name in PRODUCTS:
            route = "upstream-cpe"
        else:
            route = "generic-review"
        packages.append(dict(name=name, version=version, build=rec["build"], route=route))
    if not packages or "security-dashboard-suite" not in py:
        raise RuntimeError("Activate the installed dashboard Conda environment first")
    return py, packages


def main():
    py, packages = inventory()
    report = Path(os.environ.get("REPORT_DIR", "security-reports"))
    out = report / "installed"
    out.mkdir(parents=True, exist_ok=True)
    from verify_prefix import verify
    verify(py, packages, out)
    components = []
    for item in packages:
        n, v = item["name"], item["version"]
        if item["route"] == "python":
            continue
        obj = {"type": "library", "name": n, "version": v,
               "bom-ref": f"conda:{n}@{v}", "purl": f"pkg:generic/{n}@{v}"}
        if n in PRODUCTS:
            obj["cpe"] = f"cpe:2.3:a:{PRODUCTS[n]}:{v}:*:*:*:*:*:*:*"
        components.append(obj)
    if not components:
        raise RuntimeError("Missing native components")
    dump(out / "native.cdx.json", {"bomFormat": "CycloneDX", "specVersion": "1.5",
                                   "version": 1, "components": components})
    req = "".join(f"{n}=={v}\n" for n, v in sorted(py.items()))
    (out / "requirements.txt").write_text(req)
    dump(out / "inventory.json", {"python": py, "conda": packages})
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "requirements.txt").write_text(req)
        subprocess.run(["trivy", "fs", "--scanners", "vuln", "--list-all-pkgs",
                        "--format", "json", "--output", str(work / "python.json"), tmp], check=True)
        trivy = json.loads((work / "python.json").read_text())
        seen = {(norm(p["Name"]), p["Version"]) for r in trivy.get("Results", [])
                for p in r.get("Packages", [])}
        missing = sorted(set(py.items()) - seen)
        if missing:
            raise RuntimeError(f"Trivy missed installed Python packages: {missing}")
        subprocess.run(["grype", "sbom:" + str(out / "native.cdx.json"), "-o", "json",
                        "--file", str(work / "native.json")], check=True)
        grype = json.loads((work / "native.json").read_text())
    issues = []
    for r in trivy.get("Results", []):
        for v in r.get("Vulnerabilities", []):
            issues.append(dict(tool="trivy-installed", id=v["VulnerabilityID"],
                package=v["PkgName"], installed_version=v["InstalledVersion"],
                fixed_version=v.get("FixedVersion", ""), severity=v.get("Severity", "UNKNOWN"),
                title=v.get("Title", v["VulnerabilityID"]), target="Conda / Python",
                line="", url=v.get("PrimaryURL", ""), description="Installed distribution"))
    for match in grype["matches"]:
        v, pkg = match["vulnerability"], match["artifact"]
        issues.append(dict(tool="grype-upstream", id=v["id"], package=pkg["name"],
            installed_version=pkg["version"], fixed_version=", ".join(v.get("fix", {}).get("versions") or []),
            severity=v.get("severity", "Unknown").upper(), title=v["id"] + " (verify upstream match)",
            target="Conda / native", line="", url=v.get("dataSource", ""),
            description="Check upstream identities and Conda build backports before remediation."))
    review = [i["name"] for i in packages if i["route"] == "generic-review"]
    summary = dict(commit=os.getenv("GITHUB_SHA", "local"), python_distributions=len(py),
                   python_checked=len(seen), conda_records=len(packages),
                   native_submitted=len(components), generic_review=review,
                   native_cpe=len(components)-len(review), findings=len(issues))
    from review_matches import review as review_all
    summary["dispositions"] = review_all(out, issues, packages)
    print("Upstream match review:", summary["dispositions"])
    dump(out / "summary.json", summary)
    dump(out / "findings.json", issues)
    lines = ["# 설치 패키지 검사", "", "대상 커밋 `" + summary["commit"] + "`", "",
             f"- Python 배포 패키지 {len(py)}개 중 Trivy 확인 {len(seen)}개",
             f"- Conda 설치 기록 {len(packages)}개 (Python 배포 패키지와 일부 중복)",
             f"- Grype 제출 {len(components)}개 중 CPE 매핑 {summary['native_cpe']}개",
             f"- 도구 탐지 {len(issues)}건 (중복 제거 전)", "",
             "[환경별 개별 검토표](review.md) · [판정 데이터](review.json)", "",
             "## CPE 매핑 한계와 보완 검증", "", "[설치 환경 검사 근거](component-checks.json) · [37건 검토표](../../docs/security-review.md)\n\n상위 프로젝트 버전 매칭은 Conda 빌드별 패치를 반영하지 않을 수 있습니다.",
             "아래 항목은 일반 패키지 식별자로 제출했으며 신뢰할 만한 CPE 매핑이 없습니다.", "",
             ", ".join(review) or "없음", "", "[설치 목록](inventory.json) · [탐지 내역](findings.json)"]
    (out / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
