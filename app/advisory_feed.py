"""Build a public read-only advisory feed from fixed CISA and NIST sources."""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import time
from html import escape
from urllib.parse import urlencode


KEV_SOURCE = "https://raw.githubusercontent.com/cisagov/kev-data/refs/heads/develop/known_exploited_vulnerabilities.json"
KEV_CATALOG = "https://www.cisa.gov/known-exploited-vulnerabilities-catalog"
NVD_API = "https://services.nvd.nist.gov/rest/json/cves/2.0"
NVD_DOCS = "https://nvd.nist.gov/developers/vulnerabilities"
KEYWORDS = ("PaperCut", "mailcow", "SOGo", "MongoDB Ops Manager", "Webmin")
CVE = re.compile(r"^CVE-[0-9]{4}-[0-9]{4,19}$")
MAX_BYTES = 16 * 1024 * 1024
MAX_PAGES = 5


def utc(value: dt.datetime) -> str:
    return value.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def timestamp(value: str) -> str:
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return utc(parsed)


def day(value: str) -> str:
    return dt.date.fromisoformat(value).isoformat()


def string(value: object, limit: int = 500) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("missing or invalid source text")
    return value.strip()[:limit]


def cve_id(value: object) -> str:
    if not isinstance(value, str) or not CVE.fullmatch(value):
        raise ValueError("invalid CVE identifier")
    return value


def fetch_json(url: str) -> dict:
    # Only the build runner contacts upstream. Reject redirects, alternate hosts and schemes.
    if url != KEV_SOURCE and not url.startswith(NVD_API + "?"):
        raise ValueError("unexpected advisory source")
    if not url.isascii() or not url.isprintable() or " " in url or "#" in url:
        raise ValueError("invalid advisory URL")
    response = subprocess.check_output([
        "curl", "--disable", "--proto", "=https", "--silent", "--show-error", "--fail",
        "--retry", "2", "--retry-delay", "8", "--max-time", "35",
        "--max-filesize", str(MAX_BYTES), "--globoff", "--write-out", "%{http_code}",
        "--header", "Accept: application/json", "--user-agent", "systemkim1-public-advisory/1.1",
        "--", url,
    ], timeout=130)
    if not response.endswith(b"200"):
        raise ValueError("upstream did not return HTTP 200")
    raw = response[:-3]
    if len(raw) > MAX_BYTES:
        raise ValueError("source response too large")
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("source document must be an object")
    return data


def normalize_kev(data: dict, now: dt.datetime) -> dict:
    rows = data["vulnerabilities"]
    if not isinstance(rows, list) or not rows or data["count"] != len(rows):
        raise ValueError("incomplete KEV catalog")
    release = timestamp(data["dateReleased"])
    cutoff = (now.date() - dt.timedelta(days=29)).isoformat()
    seen = set()
    recent = []
    for row in rows:
        identifier = cve_id(row["cveID"])
        if identifier in seen:
            raise ValueError("duplicate KEV record")
        seen.add(identifier)
        added = day(row["dateAdded"])
        if cutoff <= added <= now.date().isoformat():
            recent.append({
                "id": identifier, "vendor": string(row["vendorProject"], 180),
                "product": string(row["product"], 180), "added": added,
                "action": string(row["requiredAction"]),
                "due": day(row["dueDate"]),
            })
    recent.sort(key=lambda row: (row["added"], row["id"]), reverse=True)
    return {"source": KEV_CATALOG, "mirror": KEV_SOURCE,
            "version": string(data["catalogVersion"], 80), "released_at": release,
            "catalog_count": len(rows), "cutoff_date": cutoff,
            "recent_count": len(recent), "items": recent[:30]}


def fetch_nvd_keyword(keyword: str, now: dt.datetime, fetch=fetch_json, pause=time.sleep) -> list[dict]:
    start = 0
    rows = []
    expected_total = None
    end = utc(now)
    begin = utc(now - dt.timedelta(days=90))
    for _ in range(MAX_PAGES):
        # Public rate limit: 5 requests per 30 seconds. Wait between requests, including keywords.
        pause(7)
        params = urlencode({"keywordSearch": keyword, "lastModStartDate": begin,
                            "lastModEndDate": end, "startIndex": start, "resultsPerPage": 200})
        data = fetch(NVD_API + "?" + params)
        total = data["totalResults"]
        hits = data["vulnerabilities"]
        if (type(total) is not int or total < 0 or data["startIndex"] != start
                or not isinstance(hits, list) or data["resultsPerPage"] != len(hits)):
            raise ValueError("invalid NVD response or pagination")
        if expected_total is None:
            expected_total = total
        elif expected_total != total:
            raise ValueError("NVD result changed during pagination")
        if start + len(hits) > total:
            raise ValueError("NVD returned more records than expected")
        for item in hits:
            cve = item["cve"]
            status = string(cve["vulnStatus"], 80)
            if status.casefold() == "rejected":
                continue
            rows.append({"id": cve_id(cve["id"]), "published_at": timestamp(cve["published"]),
                         "modified_at": timestamp(cve["lastModified"]), "status": status})
        start += len(hits)
        if start == total:
            return rows
        if not hits:
            raise ValueError("NVD returned an incomplete page")
    raise ValueError("NVD pagination limit reached; no partial feed published")


def collect(fetch=fetch_json, pause=time.sleep, now=None) -> dict:
    fixed_clock = now is not None
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    kev = normalize_kev(fetch(KEV_SOURCE), now)
    records = {}
    for keyword in KEYWORDS:
        for row in fetch_nvd_keyword(keyword, now, fetch, pause):
            if row["id"] in records:
                previous = records[row["id"]]
                comparable = {key: value for key, value in previous.items() if key != "keywords"}
                if comparable != row:
                    raise ValueError("inconsistent NVD duplicate")
                if keyword not in previous["keywords"]:
                    previous["keywords"].append(keyword)
            else:
                records[row["id"]] = {**row, "keywords": [keyword]}
    items = sorted(records.values(), key=lambda row: (row["modified_at"], row["id"]), reverse=True)
    finished = now if fixed_clock else dt.datetime.now(dt.timezone.utc)
    return {"schema": 1, "started_at": utc(now), "fetched_at": utc(finished), "kev": kev,
            "nvd": {"source": NVD_DOCS, "keywords": list(KEYWORDS),
                    "window_start": utc(now - dt.timedelta(days=90)),
                    "matches": len(items), "items": items[:50]}}


def render(data: dict | None) -> str:
    if data is None:
        return '<p>자동 공지 데이터는 공식 출처 수집이 완료된 배포에서 표시됩니다.</p>'
    kev, nvd = data["kev"], data["nvd"]
    local_time = dt.datetime.fromisoformat(data["fetched_at"].replace("Z", "+00:00")).astimezone(
        dt.timezone(dt.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M")
    def link(identifier: str) -> str:
        return f'<a href="https://nvd.nist.gov/vuln/detail/{escape(identifier)}">{escape(identifier)}</a>'
    kev_rows = "".join(
        f'<tr><td>{link(r["id"])}</td><td>{escape(r["vendor"])} / {escape(r["product"])}</td>'
        f'<td>{escape(r["added"])}</td><td>{escape(r["action"])}</td></tr>'
        for r in kev["items"])
    nvd_rows = "".join(
        f'<tr><td>{link(r["id"])}</td><td>{escape(", ".join(r["keywords"]))}</td>'
        f'<td>{escape(r["published_at"])}</td><td>{escape(r["modified_at"])}</td><td>{escape(r["status"])}</td></tr>'
        for r in nvd["items"])
    return f"""
    <p><b>마지막 수집 {local_time} KST</b> · UTC <time id="feed-fetched" datetime="{escape(data['fetched_at'])}">{escape(data['fetched_at'])}</time>
    <br><b id="feed-freshness">12시간 이상 지난 데이터는 갱신 지연 여부를 확인하세요.</b></p>
    <p>갱신은 예약 실행으로 이루어지며, 수집 오류 시 마지막 성공 페이지가 유지됩니다.
    자동 검색 결과는 실제 설치 또는 영향 여부를 확인한 결과가 아닙니다.</p>
    <div id="filter-box" hidden>
    <label for="query">아래 두 표에서 CVE 번호·제품·제조사 또는 검색어 찾기</label>
    <input id="query" type="search" maxlength="100" placeholder="예시 GLPI, Webmin, CVE-2026-161211" autocomplete="off">
    <p id="result-count" role="status"></p></div>
    <h3>CISA KEV · 실제 악용 확인 목록</h3>
    <p>공식 카탈로그 갱신 시각 (UTC): {escape(kev['released_at'])} · 전체 {kev['catalog_count']}건 ·
    최근 30일 등록 {kev['recent_count']}건 (최신 최대 30건 표시).
    <a href="{KEV_CATALOG}">CISA 원문</a> · <a href="{KEV_SOURCE}">CISA 공식 미러</a></p>
    <div class="table-scroll"><table><thead><tr><th>CVE</th><th>제품</th><th>KEV 등록일</th><th>CISA 권고 조치</th></tr></thead>
    <tbody>{kev_rows or '<tr><td colspan="4">기간 내 신규 등록 없음</td></tr>'}</tbody></table></div>
    <h3>NVD · 관심 제품 최근 수정 CVE 검색</h3>
    <p>최근 90일 수정 기준: {escape(", ".join(nvd['keywords']))} · 중복 제외 {nvd['matches']}건 (최신 최대 50건 표시).
    키워드 검색은 제품 영향 및 수정 버전의 최종 판정이 아닙니다. 제조사 공지를 확인하세요.
    <a href="{NVD_DOCS}">NVD API 공식 문서</a></p>
    <div class="table-scroll"><table><thead><tr><th>CVE</th><th>검색어</th><th>최초 공개 UTC</th><th>수정 UTC</th><th>NVD 상태</th></tr></thead>
    <tbody>{nvd_rows or '<tr><td colspan="5">검색 기간 내 결과 없음</td></tr>'}</tbody></table></div>
    <p><small>This product uses data from the NVD API but is not endorsed or certified by the NVD.</small></p>
    <p><a href="latest.json">자동 수집 데이터 (JSON)</a></p>
    """
