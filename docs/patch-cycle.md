# Linux 보안 업데이트 추적

아래 표는 2026-12-28 원본 패키지 경고 23건 중 추가 확인이 필요했던 10건의 **소스 교체 전** 상태다. 프로젝트 전용 [소스 수정 및 재설치 안내](source-fixes.md)를 따르고 실제 적용 여부는 해당 실행 결과로 확인한다. [현재 판정](../security-reports/installed/review.md)과 [실행별 빌드 비교](../security-reports/installed/patch-plan.json)를 함께 확인한다.

| 대상 | CVE | 원본 패키지 기준 |
|---|---|---|
| python 3.15.3 | [CVE-2026-147483](https://www.cve.org/CVERecord?id=CVE-2026-147483) | 3.15.4 미만 영향. Linux 서버 프로세스의 connect 차단. 수정 빌드 필요 |
| libsqlite 3.55.0 | [CVE-2026-154740](https://www.cve.org/CVERecord?id=CVE-2026-154740) | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| libsqlite 3.55.0 | [CVE-2026-154739](https://www.cve.org/CVERecord?id=CVE-2026-154739) | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| ld_impl_linux-64 2.46.1 | [CVE-2026-3442](https://www.cve.org/CVERecord?id=CVE-2026-3442) | XCOFF 대상과 별도 libbfd 파일 미확인. 서버 exec 차단. 패치 추적 |
| libsqlite 3.55.0 | [CVE-2026-154742](https://www.cve.org/CVERecord?id=CVE-2026-154742) | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| libsqlite 3.55.0 | [CVE-2026-154741](https://www.cve.org/CVERecord?id=CVE-2026-154741) | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| ld_impl_linux-64 2.46.1 | [CVE-2026-3441](https://www.cve.org/CVERecord?id=CVE-2026-3441) | XCOFF 대상과 별도 libbfd 파일 미확인. 서버 exec 차단. 패치 추적 |
| libsqlite 3.55.0 | [CVE-2026-152923](https://www.cve.org/CVERecord?id=CVE-2026-152923) | FTS5 활성. 서버의 SQLite 사용 제한. 라이브러리 패치 필요 |
| ld_impl_linux-64 2.46.1 | [CVE-2026-4647](https://www.cve.org/CVERecord?id=CVE-2026-4647) | XCOFF 대상과 별도 libbfd 파일 미확인. 서버 exec 차단. 패치 추적 |
| python 3.15.3 | [CVE-2026-19552](https://www.cve.org/CVERecord?id=CVE-2026-19552) | 3.15.4 미만 영향. Linux 서버 프로세스의 connect 차단. 수정 빌드 필요 |

매일 12시 17분(한국 시간)과 main 푸시 및 main 수동 실행에서 conda-forge linux-64의 호환 안정 빌드를 조회한다. Python 3.15 GIL 빌드, SQLite 3.x 및 Binutils 2.x bootstrap 링커만 대상으로 한다. 동일 버전의 재빌드도 검증한다. 개별 CVE 수정 공지에 관계없이 이 범위의 호환 업데이트를 함께 적용한다. 상위 프로젝트 발표와 채널 배포 사이에는 시차가 있다.

격리된 환경에 설치한 패키지와 Docker 이미지가 테스트를 통과하고 정책 검사와 신규 High·Critical 비교가 통과하면 환경 파일과 Dockerfile을 결과와 함께 main에 기록한다. 배포 이미지가 없거나 빌드 충돌이 발생하면 기존 커밋을 유지하고 다음 주기에 재시도한다. 자동 변경은 저장소에 한정된다. 변경 후에도 원본 경고와 빌드별 수정 근거를 대조해야 한다. 미탐지 자체를 패치 증거로 간주하지 않는다.

기존 프로세스 제한은 대시보드에 한정된다. 다른 프로그램의 SQLite FTS5, Python 클라이언트 및 외부 오브젝트 링크에는 적용되지 않는다.

## 2026-12-28 공식 배포 재확인

| 프로젝트 | 발표 및 수정 근거 | conda-forge linux-64 호환 빌드 |
|---|---|---|
| [CPython](https://www.python.org/downloads/) | 2건의 3.15 계열 영향 상한은 3.15.4 미만이다. 수정 커밋은 있으나 해당 안정판은 확인되지 않았다. | [3.15.3](https://anaconda.org/conda-forge/python/files) |
| [SQLite](https://sqlite.org/changes.html) | FTS5 5건은 3.55.0까지 영향이 등록됐다. 후속 안정판은 확인되지 않았다. | [3.55.0](https://anaconda.org/conda-forge/libsqlite/files) |
| [GNU Binutils](https://sourceware.org/binutils/) | 2.47 출시. CVE-2026-3441·3442는 2.47 미만 영향. CVE-2026-4647은 [Debian 추적 기록](https://security-tracker.debian.org/tracker/CVE-2026-4647)이 [수정 커밋](https://sourceware.org/git/gitweb.cgi?p=binutils-gdb.git;h=9e99dbc1f19ffaf18d0250788951706066ebe7f2)을 2.47에 연결한다. | [2.46.1 bootstrap](https://anaconda.org/conda-forge/ld_impl_linux-64/files) |

### CVE 등록기관이 참조한 소스 변경

- CVE-2026-147483 · [04a2d78c](https://github.com/python/cpython/commit/04a2d78c194449a288525b58f071756d183ac625) · [03cc8bb1](https://github.com/python/cpython/commit/03cc8bb1ea4d62d069124cebba437e2c7145021c) · [095a8c22](https://github.com/python/cpython/commit/095a8c223edea836e093e11c96bbc324a8e73ad8)
- CVE-2026-154740 · [2e21a28e](https://github.com/sqlite/sqlite/commit/2e21a28e8d6f579abceae3e995797a866e83356e)
- CVE-2026-154739 · [2f98790d](https://github.com/sqlite/sqlite/commit/2f98790dd224128726c92a5771334d50fbab5f3a)
- CVE-2026-154742 · [2e21a28e](https://github.com/sqlite/sqlite/commit/2e21a28e8d6f579abceae3e995797a866e83356e)
- CVE-2026-154741 · [028c36f0](https://github.com/sqlite/sqlite/commit/028c36f0c9d947aae67fe00aa37b7464c6596d7a)
- CVE-2026-152923 · [3504ed01](https://github.com/sqlite/sqlite/commit/3504ed01978e059f6cdc1610d91e6ce77b59cd2b)
- CVE-2026-19552 · [8dde46ea](https://github.com/python/cpython/commit/8dde46eaa6baf5f027a7234845b20d50b509624e) · [5ae6ca4a](https://github.com/python/cpython/commit/5ae6ca4a8d4e44c6b82c95d559e80c3b52f939b6) · [e71fc0b3](https://github.com/python/cpython/commit/e71fc0b3e4b3c65630396a0dab7ca347ccb6ef62)

위 근거만으로 현재 설치 빌드에 수정 사항이 반영됐다고 판정하지 않는다.
