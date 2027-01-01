# 기존 경고의 설치 환경 재검증

Linux x86-64 전용 Conda 환경에서 설치 근거와 스캐너 탐지 여부를 따로 기록합니다.
미탐지는 수정의 근거로 사용하지 않습니다. 버전이나 근거가 달라지면 재검토합니다.

[검사 근거](component-checks.json) · [판정 기준](../../docs/source-fixes.md) · [신규 포함 전체 결과](review.md)

| 패키지 | 설치 버전 | 등록 정보 | 이번 탐지 | 판정 | 근거 |
|---|---|---|---|---|---|
| python | 3.15.3 | [CVE-2026-103995](https://www.cve.org/CVERecord?id=CVE-2026-103995) | 탐지 | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| python | 3.15.3 | [CVE-2026-107784](https://www.cve.org/CVERecord?id=CVE-2026-107784) | 탐지 | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| python | 3.15.3 | [CVE-2026-115559](https://www.cve.org/CVERecord?id=CVE-2026-115559) | 탐지 | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| python | 3.15.3 | [CVE-2026-115791](https://www.cve.org/CVERecord?id=CVE-2026-115791) | 탐지 | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| python | 3.15.3 | [CVE-2026-116566](https://www.cve.org/CVERecord?id=CVE-2026-116566) | 탐지 | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| python | 3.15.3 | [CVE-2026-147483](https://www.cve.org/CVERecord?id=CVE-2026-147483) | 탐지 | source-fixed | CPython 3.15 공식 수정 모듈 SHA-256 확인 |
| python | 3.15.3 | [CVE-2026-16052](https://www.cve.org/CVERecord?id=CVE-2026-16052) | 탐지 | outside-range | CVE 등록기관의 3.15 계열 영향 범위는 3.15.3 미만 |
| python | 3.15.3 | [CVE-2026-19552](https://www.cve.org/CVERecord?id=CVE-2026-19552) | 탐지 | source-fixed | CPython 3.15 공식 수정 모듈 SHA-256 확인 |
| libsqlite | 3.55.0 | [CVE-2026-152923](https://www.cve.org/CVERecord?id=CVE-2026-152923) | 탐지 | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| libsqlite | 3.55.0 | [CVE-2026-154739](https://www.cve.org/CVERecord?id=CVE-2026-154739) | 탐지 | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| libsqlite | 3.55.0 | [CVE-2026-154740](https://www.cve.org/CVERecord?id=CVE-2026-154740) | 탐지 | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| libsqlite | 3.55.0 | [CVE-2026-154741](https://www.cve.org/CVERecord?id=CVE-2026-154741) | 탐지 | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| libsqlite | 3.55.0 | [CVE-2026-154742](https://www.cve.org/CVERecord?id=CVE-2026-154742) | 탐지 | source-fixed | SQLite 3.55.0에 FTS5 수정 4개 적용, 실제 로드 및 무결성 검사 통과 |
| libgcc | 16.2.0 | [CVE-2023-4039](https://www.cve.org/CVERecord?id=CVE-2023-4039) | 탐지 | outside-scope | AArch64 대상 컴파일러 문제. 이 환경은 x86-64 런타임 |
| libgomp | 16.2.0 | [CVE-2023-4039](https://www.cve.org/CVERecord?id=CVE-2023-4039) | 탐지 | outside-scope | AArch64 대상 컴파일러 문제. 이 환경은 x86-64 런타임 |
| libuuid | 2.42.4 | [CVE-2026-3184](https://www.cve.org/CVERecord?id=CVE-2026-3184) | 탐지 | outside-scope | 검사한 Conda 환경에 login 명령 없음 |
| libuuid | 2.42.4 | [CVE-2026-53613](https://www.cve.org/CVERecord?id=CVE-2026-53613) | 탐지 | outside-scope | Conda 환경에 mount 및 libmount.so 없음 |
| libzlib | 1.3.2 | [CVE-2026-85091](https://www.cve.org/CVERecord?id=CVE-2026-85091) | 탐지 | backport | conda-forge 빌드 4의 수정 라이브러리 로드 경로·해시·압축 왕복 확인 |
| ld_impl_linux-64 | 2.46.1 | [CVE-2026-3441](https://www.cve.org/CVERecord?id=CVE-2026-3441) | 탐지 | source-fixed | GNU ld 2.47 소스 빌드 검증. Conda 원본 메타데이터는 2.46.1 |
| ld_impl_linux-64 | 2.46.1 | [CVE-2026-3442](https://www.cve.org/CVERecord?id=CVE-2026-3442) | 탐지 | source-fixed | GNU ld 2.47 소스 빌드 검증. Conda 원본 메타데이터는 2.46.1 |
| ld_impl_linux-64 | 2.46.1 | [CVE-2026-4647](https://www.cve.org/CVERecord?id=CVE-2026-4647) | 탐지 | source-fixed | GNU ld 2.47 소스 빌드 검증. Conda 원본 메타데이터는 2.46.1 |
| ld_impl_linux-64 | 2.46.1 | [CVE-2026-6844](https://www.cve.org/CVERecord?id=CVE-2026-6844) | 탐지 | outside-scope | 검사한 Conda 환경에 readelf 명령 없음 |
| ld_impl_linux-64 | 2.46.1 | [CVE-2026-6845](https://www.cve.org/CVERecord?id=CVE-2026-6845) | 탐지 | outside-scope | 검사한 Conda 환경에 readelf 명령 없음 |
