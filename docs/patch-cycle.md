# Linux 보안 업데이트 추적

2026-12-28 기준 원본 23건 중 다음 10건의 패치 확인이 필요하다. [현재 판정](../security-reports/installed/review.md)과 [실행별 빌드 비교](../security-reports/installed/patch-plan.json)를 함께 확인한다.

| 대상 | CVE | 현재 조치 |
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
