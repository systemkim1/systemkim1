"""Scope upstream matches to this Linux prefix without editing scanner output."""
from pathlib import Path
import json

PY_FIXED = {"107784", "115559", "116566", "16052", "103995", "115791"}
PY_OPEN = {"147483", "19552"}
SQLITE = {"154740", "154739", "154742", "154741", "152923"}


def classify(issue, records, checks):
    name, cve = issue["package"], issue["id"]
    row = records.get(name, {})
    ver = row.get("version")
    unknown = ("review", "신규 또는 구성 변경. 개별 검토 필요")
    if (issue["tool"] != "grype-upstream" or not ver or ver != issue["installed_version"]
            or checks.get("architecture") != "x86_64"):
        return unknown
    if name in {"libgcc", "libgomp"} and ver == "16.2.0" and cve == "CVE-2023-4039":
        return "outside-scope", "AArch64 대상 컴파일러 문제. 이 환경은 x86-64 런타임"
    if not cve.startswith("CVE-2026-"):
        return unknown
    n = cve[9:]
    proof = checks.get("source_builds", {})
    if name == "python" and ver == checks.get("python") == "3.15.3":
        if n in PY_FIXED:
            return "outside-range", "CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만"
        if n in PY_OPEN and proof.get("ssl") and proof.get("http.client"):
            return "source-fixed", "CPython 3.15 공식 수정 모듈 SHA-256 확인"
        if n in PY_OPEN:
            return "open", "3.15.4 미만 영향. Linux 서버 프로세스의 connect 차단. 수정 빌드 필요"
    if name == "libzlib" and n == "85091" and ver == "1.3.2" and row["build"] == "hc0fcb76_4":
        return "backport", "conda-forge 빌드 4에서 수정 패치 반영"
    if name == "libsqlite" and ver == checks.get("sqlite") == "3.55.0" and n in SQLITE and checks.get("fts5"):
        if proof.get("fts5"):
            return "source-fixed", "SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과"
        return "open", "FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요"
    tool = None
    if name == "libuuid" and ver == "2.42.4":
        tool = {"3184": "login", "53613": "mount"}.get(n)
    if name == "ld_impl_linux-64" and ver == "2.46.1":
        if n in {"6844", "6845"}:
            tool = "readelf"
        if n in {"3441", "3442", "4647"}:
            if proof.get("ld") and "2.47" in proof.get("linker", ""):
                return "source-fixed", "GNU ld 2.47 소스 빌드 검증. Conda 원본 메타데이터는 2.46.1"
            targets = checks.get("ld_targets", [])
            if targets and checks.get("bfd_libraries") == [] and not any("coff" in t.lower() or "aix" in t.lower() for t in targets):
                return "limited", "XCOFF 대상과 별도 libbfd 파일 미확인. 서버 exec 차단. 패치 추적"
            return "review", "BFD/XCOFF 구성 및 패치 확인 필요"
    if tool and checks["tools"].get(tool) is False:
        return "outside-scope", f"검사한 Conda 환경에 {tool} 명령 없음"
    return unknown


def review(out: Path, issues, packages):
    checks = json.loads((out / "component-checks.json").read_text())
    records = {p["name"]: p for p in packages}
    rows = []
    for item in issues:
        state, why = classify(item, records, checks)
        rows.append({**item, "state": state, "reason": why})
    counts = {s: sum(r["state"] == s for r in rows) for s in sorted({r["state"] for r in rows})}
    lines = ["# 설치 환경별 CVE 검토", "",
             "Linux x86-64 프로젝트 환경 기준. 원본 탐지와 심각도는 그대로 유지한다.",
             "source-fixed는 검사한 프로젝트 환경의 소스 수정이다. 원본 Conda 패키지와 잠금 파일만 재설치하면 적용되지 않는다.", "",
             "open은 수정 필요, limited는 노출 제한 및 패치 확인 필요, review는 추가 검토 대상이다.",
             "outside-range는 버전 범위 밖, outside-scope는 해당 도구 또는 아키텍처 부재, backport는 배포판 수정이다.",
             "Linux의 connect·exec 및 SQLite 차단은 대시보드 프로세스에 한정된다. 다른 Conda 프로그램은 별도 조치가 필요하다.", "",
             "[원본](findings.json) · [설치 근거](component-checks.json) · [버전 및 패치 출처](../../docs/security-review.md)", "",
             "| 패키지 | CVE | 등급 | 판정 | 근거 |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append("| {package} {installed_version} | {id} | {severity} | {state} | {reason} |".format(**r))
    pending = [r for r in rows if r["state"] in {"open", "limited", "review"}]
    lines += ["", "## 후속 확인", "", f"패치 또는 적용 범위 확인 대상 {len(pending)}건. 원본 경고는 유지한다.", ""]
    for item in pending:
        cve = item["id"]
        name = item["package"]
        lines.append(f"- [{cve}](https://www.cve.org/CVERecord?id={cve}) · "
                     f"[{name} 배포 빌드](https://anaconda.org/conda-forge/{name}/files)")
    (out / "review.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "review.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
    return counts
