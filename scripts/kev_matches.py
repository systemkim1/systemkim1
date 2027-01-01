"""Compare the current run's CVE identifiers with the complete CISA KEV catalog."""
import json
import re
import sys
from pathlib import Path

CVE = re.compile(r"CVE-[0-9]{4}-[0-9]{4,19}")


def compare(catalog, report, commit):
    ids = catalog["ids"]
    if (not isinstance(ids, list) or not ids or len(ids) != catalog["count"]
            or not all(isinstance(i, str) and CVE.fullmatch(i) for i in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("Invalid KEV index")
    meta = report["metadata"]
    if not commit or meta["sha"] != commit or len(report["findings"]) != meta["total_findings"]:
        raise ValueError("Stale or incomplete scan")
    candidates = {r["id"] for r in report["findings"] if CVE.fullmatch(r["id"])}
    matches = sorted(candidates.intersection(ids))
    return dict(status="review" if matches else "no_match", commit=commit,
                catalog_version=catalog["version"], catalog_count=len(ids),
                unique_cves=len(candidates), matched_count=len(matches), matches=matches)


def main(index_file, directory, commit):
    folder = Path(directory)
    data = compare(json.loads(Path(index_file).read_bytes()),
                   json.loads((folder / "all-vulnerabilities.json").read_bytes()), commit)
    lines = ["# CISA KEV 대조", "",
             f"전체 KEV {data['catalog_count']}건 · 검사에서 식별한 고유 CVE {data['unique_cves']}건 · 일치 {data['matched_count']}건",
             "", "일치 항목은 제조사의 영향 범위와 설치된 패치를 우선 확인하세요. 일치 여부만으로 침해나 안전을 판정할 수 없습니다.", ""]
    for identifier in data["matches"]:
        lines.append(f"- [{identifier}](https://nvd.nist.gov/vuln/detail/{identifier})")
    (folder / "KEV_MATCHES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (folder / "kev-matches.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    if data["matches"]:
        print("::warning::CISA KEV matches require priority review")
    print(lines[2])


if __name__ == "__main__":
    main(*sys.argv[1:])
