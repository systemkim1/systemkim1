# 설치 패키지 보안 검토 · 2026-12-27

[기존 37건](https://github.com/systemkim1/systemkim1/blob/451c01c82aa3a04932409f92e65f934faad53c75/security-reports/installed/findings.json) · [검사한 코드](https://github.com/systemkim1/systemkim1/commit/68171fdff7e352f2750eab6ed8dc7f538658ac71) · [재검사 23건](https://github.com/systemkim1/systemkim1/blob/285247765cd1ecf5ae3e0c7007b1f8f91a6fb7d3/security-reports/installed/findings.json) · [구성 검증 결과](https://github.com/systemkim1/systemkim1/blob/285247765cd1ecf5ae3e0c7007b1f8f91a6fb7d3/security-reports/installed/component-checks.json) · [설치 목록](https://github.com/systemkim1/systemkim1/blob/285247765cd1ecf5ae3e0c7007b1f8f91a6fb7d3/security-reports/installed/inventory.json)

GitHub Actions의 Linux x86-64 프로젝트 Conda 환경을 기준으로 한다. 개인 PC, 실행기 운영체제 전체, 컨테이너의 모든 시스템 패키지는 이 집계에 포함하지 않았다.

## 재진단 결과

2026-12-27 20:46 KST 기준 기존 37건 중 14건이 재탐지되지 않았다. 새로 추가된 패키지·CVE 조합은 없다. 남은 Grype 상위 프로젝트 매칭 23건의 등급은 Critical 0, High 6, Medium 14, Low 2, Negligible 1이다. 별도 예외 목록으로 경고를 숨기지 않았다.

| 상태 | 건수 | 근거 |
|---|---:|---|
| 재검사 미탐지 | 14 | Semgrep 네이티브 엔진으로 분리해 mcp 5건과 wcmatch 2건 제거. Python 3.15.3 전환 후 7건 미탐지 |
| 탐지되지만 등록 영향 버전 밖 | 6 | Python 3.15.3과 CVE 등록기관의 3.15 계열 범위 대조 |
| 탐지되지만 해당 구성요소 또는 아키텍처 없음 | 6 | AArch64 대상 2건, login 및 mount 2건, readelf 2건 |
| 배포 빌드에 수정 반영 | 1 | libzlib 1.3.2 hc0fcb76_4 확인 |
| 패치 또는 영향 확인 필요 | 10 | SQLite 5건, Binutils 3건, Python 2건. 이 중 High는 SQLite 2건과 Binutils 2건 |

[Python](https://github.com/systemkim1/systemkim1/actions/runs/52103486057)과 [Conda](https://github.com/systemkim1/systemkim1/actions/runs/52103485987)에서 각 3개 테스트가 통과했다. [보안 작업](https://github.com/systemkim1/systemkim1/actions/runs/52103486090)에서 설치 환경 테스트 3개, 컨테이너 기동 검사와 기능 진단 18개가 통과했다. Semgrep은 42개 파일에 1,074개 규칙을 적용해 0건, Gitleaks는 0건이었다. [정책](https://github.com/systemkim1/systemkim1/blob/285247765cd1ecf5ae3e0c7007b1f8f91a6fb7d3/security-reports/summary/policy.json)은 High 50건까지 허용하므로 성공 표시만으로 패치 여부를 판단할 수 없다.

## 남은 위험과 후속 조치

- **Python 2건** — CVE-2026-147483과 CVE-2026-19552는 등록된 영향 범위에 3.15.3이 포함된다. [Python 배포 목록](https://www.python.org/downloads/)과 conda-forge에서 3.15.4 이상 수정 빌드를 확인하면 환경, CI, 컨테이너를 함께 갱신하고 재검사한다. 외부 권고 수집은 HTTPS curl로 분리했다.
- **SQLite 5건** — 3.55.0에서 FTS5 활성화를 확인했다. 서버는 SQL 입력을 받지 않으며 Python 감사 훅으로 SQLite 연결을 막는다. [SQLite 변경 이력](https://sqlite.org/changes.html)과 배포 빌드의 수정 근거를 각 CVE에 대조할 때까지 열어 둔다.
- **Binutils 3건** — BFD/XCOFF 관련 항목이다. 설치된 링커의 출력 형식 목록만으로 입력 처리 가능성을 배제할 수 없다. 대시보드는 외부 오브젝트를 링크하지 않는다. 빌드 작업에서 신뢰하지 않는 오브젝트를 처리하지 말고 수정 빌드를 재확인한다.
- **적용 범위** — 서비스의 Python 감사 훅은 SQLite 연결, 외부 소켓 연결, 일부 프로세스 실행 경로를 제한한다. 운영체제 격리나 라이브러리 패치와 같은 수준의 보호를 제공하지 않는다. 별도 프로세스와 CI 도구에는 적용되지 않는다. 배포 환경, CPU, 도구 구성이 바뀌면 적용 여부를 다시 판정한다.

## 기존 37건의 개별 검토

원본에서 동일 CVE가 libgcc와 libgomp에 각각 기록되어 고유 CVE는 36개다. 심각도는 최초 보고서 값이다. 마지막 열은 설치 환경에서 패키지명과 CVE 번호가 모두 일치하는 경우를 표시한다. 미탐지만으로 수정 완료를 판정하지 않는다. CVE 번호를 클릭하면 등록기관의 영향 버전과 참고 링크를 확인할 수 있다.

| 번호 | 기존 패키지 | CVE | 심각도 | 판단 및 조치 | 재검사 |
|---:|---|---|---|---|---|
| 1 | mcp 1.29.0 | [CVE-2026-115563](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/115xxx/CVE-2026-115563.json) | HIGH | 환경에서 제거 · Semgrep 네이티브 엔진으로 전환. Python 프런트엔드 재설치 금지 검사 | 미탐지 |
| 2 | mcp 1.29.0 | [CVE-2026-116684](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/116xxx/CVE-2026-116684.json) | MEDIUM | 환경에서 제거 · Semgrep 네이티브 엔진으로 전환. Python 프런트엔드 재설치 금지 검사 | 미탐지 |
| 3 | mcp 1.29.0 | [CVE-2026-116685](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/116xxx/CVE-2026-116685.json) | MEDIUM | 환경에서 제거 · Semgrep 네이티브 엔진으로 전환. Python 프런트엔드 재설치 금지 검사 | 미탐지 |
| 4 | mcp 1.29.0 | [CVE-2026-116686](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/116xxx/CVE-2026-116686.json) | MEDIUM | 환경에서 제거 · Semgrep 네이티브 엔진으로 전환. Python 프런트엔드 재설치 금지 검사 | 미탐지 |
| 5 | mcp 1.29.0 | [CVE-2026-59951](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/59xxx/CVE-2026-59951.json) | MEDIUM | 환경에서 제거 · Semgrep 네이티브 엔진으로 전환. Python 프런트엔드 재설치 금지 검사 | 미탐지 |
| 6 | wcmatch 8.5.2 | [CVE-2026-132276](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/132xxx/CVE-2026-132276.json) | MEDIUM | 환경에서 제거 · Semgrep 네이티브 엔진으로 전환. Python 프런트엔드 재설치 금지 검사 | 미탐지 |
| 7 | wcmatch 8.5.2 | [CVE-2026-141598](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/141xxx/CVE-2026-141598.json) | MEDIUM | 환경에서 제거 · Semgrep 네이티브 엔진으로 전환. Python 프런트엔드 재설치 금지 검사 | 미탐지 |
| 8 | python 3.12.16 | [CVE-2026-107784](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/107xxx/CVE-2026-107784.json) | MEDIUM | Windows 압축 경로 필터 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.3 미만 | 탐지 |
| 9 | libgcc 16.2.0 | [CVE-2023-4039](https://github.com/CVEProject/cvelistV5/blob/main/cves/2023/4xxx/CVE-2023-4039.json) | MEDIUM | 해당 아키텍처 아님 · AArch64 대상 컴파일러 문제. Linux x86-64 런타임 확인 | 탐지 |
| 10 | libgomp 16.2.0 | [CVE-2023-4039](https://github.com/CVEProject/cvelistV5/blob/main/cves/2023/4xxx/CVE-2023-4039.json) | MEDIUM | 해당 아키텍처 아님 · AArch64 대상 컴파일러 문제. Linux x86-64 런타임 확인 | 탐지 |
| 11 | python 3.12.16 | [CVE-2026-147483](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/147xxx/CVE-2026-147483.json) | MEDIUM | HTTP 응답 길이 처리 · 패치 대기 · 3.15.4 미만. 외부 피드는 curl로 수집, 서비스 외부 연결 차단 | 탐지 |
| 12 | python 3.12.16 | [CVE-2025-12781](https://github.com/CVEProject/cvelistV5/blob/main/cves/2025/12xxx/CVE-2025-12781.json) | MEDIUM | Base64 대체 문자 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.0a6 미만 | 미탐지 |
| 13 | libzlib 1.3.2 | [CVE-2026-85091](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/85xxx/CVE-2026-85091.json) | HIGH | 배포판 패치 · [conda-forge 빌드 4](https://github.com/conda-forge/zlib-feedstock/commit/7b9eee4ca8f47dcb1443b6f220bf3e77e98e0b0a)로 고정 | 탐지 |
| 14 | libsqlite 3.55.0 | [CVE-2026-154740](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/154xxx/CVE-2026-154740.json) | HIGH | 패치 확인 필요 · FTS5 관련. 대시보드의 SQLite 연결 금지와 회귀 테스트 적용 | 탐지 |
| 15 | libsqlite 3.55.0 | [CVE-2026-154739](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/154xxx/CVE-2026-154739.json) | HIGH | 패치 확인 필요 · FTS5 관련. 대시보드의 SQLite 연결 금지와 회귀 테스트 적용 | 탐지 |
| 16 | python 3.12.16 | [CVE-2025-15366](https://github.com/CVEProject/cvelistV5/blob/main/cves/2025/15xxx/CVE-2025-15366.json) | MEDIUM | IMAP 명령 처리 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.0a6 미만 | 미탐지 |
| 17 | libuuid 2.42.4 | [CVE-2026-3184](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/3xxx/CVE-2026-3184.json) | MEDIUM | 대상 도구 분리 · login은 libuuid 라이브러리와 별개. 해당 명령은 Conda 환경에 없음 | 탐지 |
| 18 | python 3.12.16 | [CVE-2025-15367](https://github.com/CVEProject/cvelistV5/blob/main/cves/2025/15xxx/CVE-2025-15367.json) | MEDIUM | POP3 명령 처리 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.0a6 미만 | 미탐지 |
| 19 | ld_impl_linux-64 2.46.1 | [CVE-2026-3442](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/3xxx/CVE-2026-3442.json) | HIGH | BFD/XCOFF · 링크 대상 형식 확인. 외부 오브젝트를 받지 않는 서비스, 빌드 도구 패치 추적 | 탐지 |
| 20 | libsqlite 3.55.0 | [CVE-2026-154742](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/154xxx/CVE-2026-154742.json) | MEDIUM | 패치 확인 필요 · FTS5 관련. 대시보드의 SQLite 연결 금지와 회귀 테스트 적용 | 탐지 |
| 21 | python 3.12.16 | [CVE-2026-115559](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/115xxx/CVE-2026-115559.json) | MEDIUM | IMAP TLS 전환 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.3 미만 | 탐지 |
| 22 | python 3.12.16 | [CVE-2026-124249](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/124xxx/CVE-2026-124249.json) | MEDIUM | 쿠키 만료 처리 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.3 미만 | 미탐지 |
| 23 | libsqlite 3.55.0 | [CVE-2026-154741](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/154xxx/CVE-2026-154741.json) | MEDIUM | 패치 확인 필요 · FTS5 관련. 대시보드의 SQLite 연결 금지와 회귀 테스트 적용 | 탐지 |
| 24 | python 3.12.16 | [CVE-2026-116566](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/116xxx/CVE-2026-116566.json) | MEDIUM | 이름 확인 입력 검증 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.3 미만 | 탐지 |
| 25 | python 3.12.16 | [CVE-2026-6019](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/6xxx/CVE-2026-6019.json) | MEDIUM | 쿠키 스크립트 출력 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.0b1 미만 | 미탐지 |
| 26 | ld_impl_linux-64 2.46.1 | [CVE-2026-3441](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/3xxx/CVE-2026-3441.json) | HIGH | BFD/XCOFF · 링크 대상 형식 확인. 외부 오브젝트를 받지 않는 서비스, 빌드 도구 패치 추적 | 탐지 |
| 27 | libsqlite 3.55.0 | [CVE-2026-152923](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/152xxx/CVE-2026-152923.json) | MEDIUM | 패치 확인 필요 · FTS5 관련. 대시보드의 SQLite 연결 금지와 회귀 테스트 적용 | 탐지 |
| 28 | python 3.12.16 | [CVE-2026-16052](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/16xxx/CVE-2026-16052.json) | LOW | 쿠키 속성 구분자 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.3 미만 | 탐지 |
| 29 | libuuid 2.42.4 | [CVE-2026-53613](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/53xxx/CVE-2026-53613.json) | HIGH | 대상 도구 분리 · mount는 libuuid 라이브러리와 별개. 해당 명령은 Conda 환경에 없음 | 탐지 |
| 30 | python 3.12.16 | [CVE-2026-3446](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/3xxx/CVE-2026-3446.json) | MEDIUM | Base64 패딩 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.0a8 미만 | 미탐지 |
| 31 | python 3.12.16 | [CVE-2026-103995](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/103xxx/CVE-2026-103995.json) | LOW | HTTP 청크 길이 처리 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.3 미만 | 탐지 |
| 32 | ld_impl_linux-64 2.46.1 | [CVE-2026-4647](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/4xxx/CVE-2026-4647.json) | MEDIUM | BFD/XCOFF · 링크 대상 형식 확인. 외부 오브젝트를 받지 않는 서비스, 빌드 도구 패치 추적 | 탐지 |
| 33 | python 3.12.16 | [CVE-2026-115791](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/115xxx/CVE-2026-115791.json) | MEDIUM | 압축 해제 CLI 경로 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.3 미만 | 탐지 |
| 34 | ld_impl_linux-64 2.46.1 | [CVE-2026-6844](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/6xxx/CVE-2026-6844.json) | MEDIUM | 도구 분리 · Conda 환경에 readelf 없음. 서버에서 실행 금지 | 탐지 |
| 35 | ld_impl_linux-64 2.46.1 | [CVE-2026-6845](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/6xxx/CVE-2026-6845.json) | MEDIUM | 도구 분리 · Conda 환경에 readelf 없음. 서버에서 실행 금지 | 탐지 |
| 36 | python 3.12.16 | [CVE-2026-19552](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/19xxx/CVE-2026-19552.json) | NEGLIGIBLE | TLS 서버 이름 확인 · 패치 대기 · 3.15.4 미만. 서비스 외부 연결 차단, 해당 함수 미사용 | 탐지 |
| 37 | python 3.12.16 | [CVE-2026-3479](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/3xxx/CVE-2026-3479.json) | NEGLIGIBLE | 리소스 경로 문서 및 동작 · 3.15.3 적용 · 등록 영향 범위는 3.15 계열 3.15.0a8 미만 | 미탐지 |

## 기존 수동 검토 10개

| 번호 | 패키지 | 변경 전 | 재검사 | 확인 근거 |
|---:|---|---|---|---|
| 1 | `_openmp_mutex` | 4.5 | 4.5 | GNU OpenMP 런타임 libgomp 및 연결 파일 확인 |
| 2 | `_python_abi3_support` | 1.0 | 1.0 | 설치 파일이 없는 ABI 호환성 메타패키지 |
| 3 | `ca-certificates` | 2026.11.20 | 2026.11.20 | CA 저장소 로드 성공, 인증 기관 113개 |
| 4 | `cpython` | 3.12.16 | 3.15.3 | 실행 중인 CPython 버전 일치 |
| 5 | `exceptiongroup` | 1.3.2 | 1.3.2 | Trivy에서 Python 배포판으로 확인. Conda 버전과 일치 |
| 6 | `libpython` | 3.12.16 | 없음 | 개별 패키지 미설치. CPython 자체는 별도로 검토 |
| 7 | `python-gil` | 3.12.16 | 3.15.3 | GIL 사용 빌드와 버전 일치 |
| 8 | `python_abi` | 3.12 | 3.15 | 인터프리터 주·부 버전 일치 |
| 9 | `tomli` | 2.5.0 | 2.5.0 | Trivy에서 Python 배포판으로 확인. Conda 버전과 일치 |
| 10 | `tzdata` | 2026e | 2026e | Asia/Seoul 시간대 파일 로드 성공 |

같은 Python 런타임을 나타내는 메타패키지는 Python CVE와 함께 검토했다. 인증서와 시간대 파일 검사는 로딩 및 기능 확인이며 최신성이나 무결성 전반을 보장하지 않는다. 일반 식별자로 제출된 항목은 CPE 자동 대조가 제한된다.

## 재검사 범위와 한계

[검사 요약](https://github.com/systemkim1/systemkim1/blob/285247765cd1ecf5ae3e0c7007b1f8f91a6fb7d3/security-reports/installed/summary.json) 기준 Python 배포판 23개 전체를 Trivy에서 확인했다. Conda 기록은 43개로 Python과 일부 중복된다. Grype에 제출한 25개 중 16개에는 상위 프로젝트 CPE를 적용했다. 일반 식별자 9개는 기존 검토 대상 7개와 아래 신규 항목 2개다.

- libedit 3.1.20260512 — 대화형 입력 편집 라이브러리. 대시보드에서 직접 사용하는 경로는 확인하지 못했다. [배포 정보](https://anaconda.org/conda-forge/libedit)와 향후 보안 공지를 대조한다.
- libmpdec 4.0.0 — 십진수 연산 라이브러리. [상위 프로젝트 4.0.1 변경 이력](https://www.bytereef.org/mpdecimal/changelog.html)은 빌드·설치 변경을 명시한다. 버전 차이만으로 보안 패치 누락을 판정하지 않았다.

다음 재검사 때는 [Conda 환경](../environment.yml)과 [검사 코드](../conda/verify_prefix.py)를 함께 검토하고 [최신 결과](../security-reports/installed/README.md)의 커밋과 설치 빌드를 확인한다. 이 문서는 위 실행 시점의 기록이다.
