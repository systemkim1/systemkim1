"""Reviewed public advisories, independent of private installation details."""
from html import escape
import json
from pathlib import Path

DATE = "2027-01-01"
PRODUCTS = [
    dict(key="paper", name="PaperCut NG / MF", category="인쇄 관리", attacks=True,
         impact="인터넷에 공개된 서버에 대한 표적 공격이 보고됐습니다. 여러 취약점을 조합하면 원격으로 코드를 실행할 수 있습니다.",
         issues={"CVE-2026-160619": "MF · Java 역직렬화로 인한 원격 코드 실행 (9.2, KEV 2026-12-30)",
                 "CVE-2026-160620": "NG/MF · 유니코드 처리 오류로 인한 권한 상승 (9.2)",
                 "CVE-2026-160621": "MF · 카드 번호 변환 스크립트 제한 미흡 (7.5)",
                 "CVE-2026-160617": "MF · 민감한 설정 노출 (7.1)",
                 "CVE-2026-94182": "NG/MF · Release Station XML-RPC 취약한 인증 (KEV 2026-12-30)",
                 "CVE-2026-160618": "MF · 외부 파일명·경로 제어 (KEV 2026-12-30)",
                 "CVE-2026-160616": "NG/MF · 외부 API 접근 제어 세분화 미흡 (KEV 2026-12-30)"},
         action="26.x는 26.0.8, 25.x는 25.0.15 이상으로 올리세요. 24.x 이하는 26.0.8 이상으로 이전하세요. 관리 화면의 외부 접근과 비정상 계정을 확인하세요.",
         source="https://www.papercut.com/kb/Main/papercut-ng-mf-security-bulletin-29-dec-2026/"),
    dict(key="mail", name="mailcow / SOGo", category="메일 서버", attacks=True,
         impact="기본 설정처럼 SOGo가 활성화된 서버에서는 로그인 없이 파일을 읽어 전체 메일함에 접근할 위험이 있습니다. 제조사가 악용 사례를 접수했습니다.",
         issues={}, action="2026-12b에 수정이 반영됐습니다. 업데이트 후 별도로 지정한 DOVECOT_MASTER_PASS를 변경하세요. 자체 구축형 mailcow 대상이며 Gmail에는 이 기준을 적용하지 않습니다.",
         source="https://mailcow.email/posts/2026/release-2026-12/"),
    dict(key="mongo", name="MongoDB Ops Manager", category="데이터베이스 관리", attacks=False,
         impact="자체 회원가입을 허용한 환경에서 비밀번호 재설정 오류로 최고 관리자 계정이 탈취될 수 있습니다.",
         issues={"CVE-2026-155101": "계정 대소문자 처리 오류 (9.8)"},
         action="8.0 계열은 8.0.29 이상, 9.0 계열은 9.0.3 이상으로 올리세요. 비밀번호 초기화와 관리 권한 변경 기록을 확인하세요.",
         source="https://www.krcert.or.kr/kr/bbs/view.do?bbsId=B0000133&menuNo=205020&nttId=73346"),
    dict(key="webmin", name="Webmin", category="서버 관리", attacks=False,
         impact="2.680 이하의 서버 관리 도구에서 인증 처리 문제가 보고됐습니다.",
         issues={"CVE-2026-156569": "부적절한 인증"},
         action="2.690 이상으로 올리고 관리 화면에 접근할 수 있는 네트워크를 제한하세요.",
         source="https://krcert.or.kr/kr/bbs/view.do?bbsId=B0000133&menuNo=205020&nttId=73347"),
]


def payload():
    return {"date": DATE, "products": PRODUCTS}


def publish(automatic=None):
    from app.advisory_feed import render
    target = Path("site/security")
    layout = Path("scripts/bulletin.html").read_text(encoding="utf-8")
    articles = []
    for p in PRODUCTS:
        issues = "".join(f'<li><code>{escape(k)}</code> {escape(v)}</li>' for k, v in p["issues"].items())
        tag = '<strong>공격 보고</strong>' if p["attacks"] else '<span>보안 권고</span>'
        articles.append(f"""<article id="{escape(p['key'])}">
        <div>{tag} {escape(p['category'])}</div><h2>{escape(p['name'])}</h2>
        <p>{escape(p['impact'])}</p>
        {f'<ul>{issues}</ul>' if issues else '<p>제조사 공지에 CVE 번호 미표기</p>'}
        <p class="action">{escape(p['action'])}</p>
        <a href="{escape(p['source'])}">공식 공지 보기 ↗</a></article>""")
    page = layout.replace("@DATE@", DATE).replace("@ITEMS@", "\n".join(articles)).replace("@FEED@", render(automatic))
    (target / "index.html").write_text(page, encoding="utf-8")
    if automatic is not None:
        (target / "latest.json").write_text(json.dumps(automatic, ensure_ascii=False, indent=2), encoding="utf-8")
    (target / "index.json").write_text(json.dumps(payload(), ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Build public security notices")
    parser.add_argument("--refresh", action="store_true", help="collect official public feeds before publishing")
    args = parser.parse_args()
    if args.refresh:
        from app.advisory_feed import collect
        publish(collect())
    else:
        publish()
