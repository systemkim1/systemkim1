# 설치 환경별 CVE 검토

Linux x86-64 프로젝트 환경 기준. 원본 탐지와 심각도는 그대로 유지한다.
open은 수정 필요, limited는 노출 제한 및 패치 확인 필요, review는 추가 검토 대상이다.
outside-range는 버전 범위 밖, outside-scope는 해당 도구 또는 아키텍처 부재, backport는 배포판 수정이다.
컨테이너 보호는 실행 중인 대시보드에 한정되며 Conda 전체에 적용되지 않는다.

[원본](findings.json) · [설치 근거](component-checks.json) · [버전 및 패치 출처](../../docs/security-review.md)

| 패키지 | CVE | 등급 | 판정 | 근거 |
|---|---|---|---|---|
| python 3.15.3 | CVE-2026-107784 | MEDIUM | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| libgcc 16.2.0 | CVE-2023-4039 | MEDIUM | outside-scope | AArch64 대상 컴파일러 문제. 이 환경은 x86-64 런타임 |
| libgomp 16.2.0 | CVE-2023-4039 | MEDIUM | outside-scope | AArch64 대상 컴파일러 문제. 이 환경은 x86-64 런타임 |
| python 3.15.3 | CVE-2026-147483 | MEDIUM | open | 3.15.4 미만 영향. 컨테이너 서버의 connect 차단. 수정 빌드 필요 |
| libzlib 1.3.2 | CVE-2026-85091 | HIGH | backport | conda-forge 빌드 4에서 수정 패치 반영 |
| libsqlite 3.55.0 | CVE-2026-154740 | HIGH | open | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| libsqlite 3.55.0 | CVE-2026-154739 | HIGH | open | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| libuuid 2.42.4 | CVE-2026-3184 | MEDIUM | outside-scope | 검사한 Conda 환경의 bin에 login 명령 없음 |
| ld_impl_linux-64 2.46.1 | CVE-2026-3442 | HIGH | limited | ld --help 대상에 XCOFF 없음. BFD 전체의 패치 여부는 미확인 |
| libsqlite 3.55.0 | CVE-2026-154742 | MEDIUM | open | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| python 3.15.3 | CVE-2026-115559 | MEDIUM | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| libsqlite 3.55.0 | CVE-2026-154741 | MEDIUM | open | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| python 3.15.3 | CVE-2026-116566 | MEDIUM | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| ld_impl_linux-64 2.46.1 | CVE-2026-3441 | HIGH | limited | ld --help 대상에 XCOFF 없음. BFD 전체의 패치 여부는 미확인 |
| libsqlite 3.55.0 | CVE-2026-152923 | MEDIUM | open | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| python 3.15.3 | CVE-2026-16052 | LOW | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| libuuid 2.42.4 | CVE-2026-53613 | HIGH | outside-scope | 검사한 Conda 환경의 bin에 mount 명령 없음 |
| python 3.15.3 | CVE-2026-103995 | LOW | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| ld_impl_linux-64 2.46.1 | CVE-2026-4647 | MEDIUM | limited | ld --help 대상에 XCOFF 없음. BFD 전체의 패치 여부는 미확인 |
| python 3.15.3 | CVE-2026-115791 | MEDIUM | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| ld_impl_linux-64 2.46.1 | CVE-2026-6844 | MEDIUM | outside-scope | 검사한 Conda 환경의 bin에 readelf 명령 없음 |
| ld_impl_linux-64 2.46.1 | CVE-2026-6845 | MEDIUM | outside-scope | 검사한 Conda 환경의 bin에 readelf 명령 없음 |
| python 3.15.3 | CVE-2026-19552 | NEGLIGIBLE | open | 3.15.4 미만 영향. 컨테이너 서버의 connect 차단. 수정 빌드 필요 |
