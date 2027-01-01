"""Refresh only the owned section after a verified main scan."""
import json
import os
from pathlib import Path
import re
import subprocess

from app.overview import summarize

START = "<!-- scan:start -->"
END = "<!-- scan:end -->"
REPO = "https://github.com/systemkim1/systemkim1"
GROUPS = {
    "Python 서버와 API": ["app/server.py", "app/runtime_guard.py"],
    "홈페이지와 보안 보고서": ["site", "scripts/bulletin.html", "app/overview.py", "app/bulletins.py"],
    "설치·패치와 의존성": ["conda", "environment.yml", "Dockerfile", "pyproject.toml", "requirements-ci.txt", "scripts/setup_conda_server.sh"],
    "검사·자동화": [".github/workflows", "scripts"],
    "테스트": ["tests"],
    "문서": ["docs", "SECURITY.md"],
}
DONE = {"outside-range", "outside-scope", "backport", "source-fixed"}


def replace(text, section):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) >= text.index(END):
        raise ValueError("Invalid README markers")
    return text.split(START)[0] + START + "\n" + section + "\n" + END + text.split(END)[1]


def recent():
    for group, paths in GROUPS.items():
        line = subprocess.check_output(["git", "log", "-1", "--format=%cs %H", "HEAD", "--", *paths], text=True).strip()
        if not line:
            continue
        date, sha = line.split()
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date) or not re.fullmatch("[a-f0-9]{40}", sha):
            raise ValueError("Invalid git metadata")
        yield f"| {group} | {date} | [변경 내용 {sha[:7]}]({REPO}/commit/{sha}) |"


def render(root, sha, run, changes):
    data = summarize(root)
    if data["commit"] != sha or data["run"] != run:
        raise ValueError("Not this run")
    def read(name):
        return json.loads((root / "installed" / name).read_bytes())
    rows = read("baseline.json")
    if len(rows) != 23 or len({(r["package"], r["id"]) for r in rows}) != 23:
        raise ValueError("Incomplete baseline")
    inventory = {p["name"]: p["version"] for p in read("inventory.json")["conda"]}
    versions = [inventory[k] for k in ("python", "libsqlite", "ld_impl_linux-64", "libzlib")]
    if not all(re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,3}", v) for v in versions):
        raise ValueError("Unexpected version")
    counts = [sum(r["state"] == state for r in rows) for state in
              ("source-fixed", "backport", "outside-range", "outside-scope")]
    pending = sum(r["state"] not in DONE for r in rows)
    review = sum(r["state"] == "review" for r in data["rows"])
    delta = data["delta"]
    diff = f"신규 {delta['added']}건 · 재검사 미탐지 {delta['absent']}건" if delta else "이전 결과와 비교 불가"
    return "\n".join([
        f"**{data['time'][:16].replace('T',' ')} KST** · [실행 기록]({REPO}/actions/runs/{run}) · [검사한 소스]({REPO}/tree/{sha})", "",
        "| 검사 범위 | 결과 |", "|---|---|",
        f"| 전체 원본 경고 | {data['total']}건 · 고유 CVE {data['unique']}개 · KEV 일치 {data['kev_count']}개 |",
        f"| 직전 검사 대비 | {diff} |",
        f"| 전체 경고 중 추가 확인 | {review}건 |",
        f"| 기존 23건의 수정 근거 | 소스 패치 {counts[0]}건 · 배포판 패치 {counts[1]}건 |",
        f"| 기존 23건의 적용 범위 | 영향 버전 밖 {counts[2]}건 · 대상 구성 없음 {counts[3]}건 · 추가 확인 {pending}건 |",
        "", f"Conda 설치 기록은 Python {versions[0]}, SQLite {versions[1]}, ld {versions[2]}, libzlib {versions[3]}입니다.",
        "프로젝트에서 교체한 파일은 [실제 실행 근거](security-reports/installed/component-checks.json)에서 확인할 수 있습니다.",
        "", "### 기능별 최근 변경", "", "| 영역 | 커밋 날짜 | 코드 비교 |", "|---|---|---|", *changes])


if __name__ == "__main__":
    path = Path("README.md")
    section = render(Path("security-reports"), os.environ["GITHUB_SHA"], os.environ["GITHUB_RUN_ID"], recent())
    path.write_text(replace(path.read_text(), section))
