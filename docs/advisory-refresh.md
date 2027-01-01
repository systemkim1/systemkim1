# 공개 보안 공지 자동 갱신

기존 GitHub Pages의 `/security/` 페이지와 설치 버전 비교 기능을 그대로 사용한다.
`Publish blog` 워크플로가 main 변경, 수동 실행, 6시간 간격의 예약 실행(한국 시간 03:17, 09:17, 15:17, 21:17 예정)에서 공식 자료를 수집하고 동일한 Pages 사이트를 배포한다.
GitHub 예약 실행은 지연될 수 있으며, 공개 저장소는 60일 동안 활동이 없으면 예약 실행이 자동 비활성화될 수 있다.

- CISA 공식 KEV 미러: 전체 카탈로그 검증, 최근 30일 등록 건수와 최신 최대 30건을 표시한다. 확인된 악용 목록이며 개별 시스템의 침해를 의미하지 않는다.
- NIST NVD CVE API: 최근 90일 수정 기록에서 PaperCut, mailcow, SOGo, MongoDB Ops Manager, Webmin 키워드 검색 결과를 수집한다. 해당 검색어와 일치한 CVE이며 실제 영향 제품이나 수정 버전 판정은 아니다. 중복 제거 후 최대 50건을 표시한다.
- 날짜: 각 출처의 공개·수정·등록 시각과 실제 마지막 성공 수집 시각을 구분한다. 12시간 이상 지난 수집 결과에는 지연 안내가 나타난다.
- 수동 검토 공지와 기존 버전 비교 규칙은 별도 기준일을 유지한다. 자동 자료가 그 규칙을 덮어쓰거나 최신 수정 버전을 임의로 결정하지 않는다.
- `security/latest.json`은 자동 수집 결과이고, 기존 `security/index.json`은 수동 검토 제품 공지이다.

수집·스키마 검증·테스트 중 하나라도 실패하면 불완전한 배포를 하지 않는다. 현재 공개 사이트의 마지막 성공 버전은 유지된다.
일반 GitHub-hosted Ubuntu 러너, 기존 Pages 배포 아티팩트(1일 보존), 무료 공개 데이터만 사용한다. AI API, API 키, 유료 서버, 메일 전송, 실제 제품 설치나 취약점 스캔은 없다.

## 확인

```sh
python -m unittest discover -s tests -p test_advisory_feed.py
node tests/versions.cjs
python -m app.bulletins --refresh
```

공식 참고:
- https://github.com/cisagov/kev-data
- https://nvd.nist.gov/developers/vulnerabilities
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule

## 2026-12-30 대응 자료

[실제 악용 사례와 조치 순서](https://systemkim1.github.io/systemkim1/security/#priority)에는 CISA가 12월 29일 등록한 Nu Html Checker, GLPI GenericObject, GLPI, CAREL boss 4건을 수동 검토한 결과를 실었다. 검토한 날짜와 자동 수집 날짜는 별개다. 사이트의 버전 비교 기능은 기존의 네 제품에만 적용한다.

[자동 수집 표 검색](https://systemkim1.github.io/systemkim1/security/#automatic)은 화면에 제공한 행에서만 동작한다. 검색어를 외부로 전송하지 않는다. 검색 결과가 없더라도 설치 목록과 제조사 공지를 별도로 대조한다.

빌드 시 curl이 필요하다. 지정된 KEV 미러와 NVD API만 HTTPS로 조회하며, 리디렉션·과대 응답·불완전한 자료는 배포하지 않는다. 공개 범위는 site 디렉터리로 한정한다.

## 저장소 보안 점검 화면

[점검 대시보드](https://systemkim1.github.io/systemkim1/security/report/)는 배포할 때 저장소에 기록된 최근 검사와 이전 최대 6회 검사를 한국 시간으로 표시한다. 외부 공지 수집 시각과 다를 수 있다. 상세 표의 검색어는 브라우저에서만 처리하며 현재 목록을 인쇄하거나 전체 공개 요약 JSON을 저장할 수 있다. 개별 경고의 근거는 검사 실행 기록과 security-reports/installed/review.md를 참고한다.

기존 예약·수동·소스 변경 배포와 함께 main 통합 검사 성공 시 기본 브랜치의 게시 자료를 다시 반영한다. PR의 페이로드나 아티팩트는 읽지 않는다. 실행 URL, 커밋, 시각, 보고서 건수를 검증하고 일치하지 않으면 배포를 중단한다. 식별자를 기준으로 KEV와 대조하며 설치 상태별 판정은 별도로 유지한다. 비교 근거가 없으면 비교 불가로 표시한다.

로컬 빌드는 저장소 루트에서 `python -m app.overview`를 실행한다. 생성한 summary.json은 Pages 배포용이며 커밋할 필요가 없다.
