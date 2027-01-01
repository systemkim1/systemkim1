# 설치 환경별 CVE 검토

Linux x86-64 프로젝트 환경 기준. 원본 탐지와 심각도는 그대로 유지한다.
source-fixed는 검사한 프로젝트 환경의 소스 수정이다. 원본 Conda 패키지와 잠금 파일만 재설치하면 적용되지 않는다.

open은 수정 필요, limited는 노출 제한 및 패치 확인 필요, review는 추가 검토 대상이다.
outside-range는 버전 범위 밖, outside-scope는 해당 도구 또는 아키텍처 부재, backport는 배포판 수정이다.
Linux의 connect·exec 및 SQLite 차단은 대시보드 프로세스에 한정된다. 다른 Conda 프로그램은 별도 조치가 필요하다.

[원본](findings.json) · [설치 근거](component-checks.json) · [버전 및 패치 출처](../../docs/security-review.md)

| 패키지 | CVE | 등급 | 판정 | 근거 |
|---|---|---|---|---|
| python 3.15.3 | CVE-2026-107784 | MEDIUM | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| libgcc 16.2.0 | CVE-2023-4039 | MEDIUM | outside-scope | AArch64 대상 컴파일러 문제. 이 환경은 x86-64 런타임 |
| libgomp 16.2.0 | CVE-2023-4039 | MEDIUM | outside-scope | AArch64 대상 컴파일러 문제. 이 환경은 x86-64 런타임 |
| python 3.15.3 | CVE-2026-147483 | MEDIUM | source-fixed | CPython 3.15 공식 수정 모듈 SHA-256 확인 |
| libzlib 1.3.2 | CVE-2026-85091 | HIGH | backport | conda-forge 빌드 4의 수정 라이브러리 로드 경로·해시·압축 왕복 확인 |
| libsqlite 3.55.0 | CVE-2026-154740 | HIGH | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| libsqlite 3.55.0 | CVE-2026-154739 | HIGH | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| libuuid 2.42.4 | CVE-2026-3184 | MEDIUM | outside-scope | 검사한 Conda 환경에 login 명령 없음 |
| ld_impl_linux-64 2.46.1 | CVE-2026-3442 | HIGH | source-fixed | GNU ld 2.47 소스 빌드 검증. Conda 원본 메타데이터는 2.46.1 |
| libsqlite 3.55.0 | CVE-2026-154742 | MEDIUM | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| python 3.15.3 | CVE-2026-115559 | MEDIUM | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| libsqlite 3.55.0 | CVE-2026-154741 | MEDIUM | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| python 3.15.3 | CVE-2026-116566 | MEDIUM | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| ld_impl_linux-64 2.46.1 | CVE-2026-3441 | HIGH | source-fixed | GNU ld 2.47 소스 빌드 검증. Conda 원본 메타데이터는 2.46.1 |
| libsqlite 3.55.0 | CVE-2026-152923 | MEDIUM | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| python 3.15.3 | CVE-2026-16052 | LOW | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| libuuid 2.42.4 | CVE-2026-53613 | HIGH | outside-scope | Conda 환경에 mount 및 libmount.so 없음 |
| python 3.15.3 | CVE-2026-103995 | LOW | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| ld_impl_linux-64 2.46.1 | CVE-2026-4647 | MEDIUM | source-fixed | GNU ld 2.47 소스 빌드 검증. Conda 원본 메타데이터는 2.46.1 |
| python 3.15.3 | CVE-2026-115791 | MEDIUM | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| ld_impl_linux-64 2.46.1 | CVE-2026-6844 | MEDIUM | outside-scope | 검사한 Conda 환경에 readelf 명령 없음 |
| ld_impl_linux-64 2.46.1 | CVE-2026-6845 | MEDIUM | outside-scope | 검사한 Conda 환경에 readelf 명령 없음 |
| python 3.15.3 | CVE-2026-19552 | NEGLIGIBLE | source-fixed | CPython 3.15 공식 수정 모듈 SHA-256 확인 |

## 후속 확인

패치 또는 적용 범위 확인 대상 0건. 원본 경고는 유지한다.

