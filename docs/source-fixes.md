# 프로젝트 환경의 소스 수정

[공식 커밋과 배포 이력](patch-cycle.md) · [실행 파일 검증](../security-reports/installed/component-checks.json) · [조치 근거](../security-reports/installed/review.md)

Linux x86-64 전용 프로젝트 환경에서만 사용한다. Bash, GCC, make, curl, unzip, Git, xz, libseccomp가 필요하다. 새 환경에서 `bash scripts/setup_conda_server.sh`를 사용한다. 이미 쓰고 있는 공유 환경에서는 실행하지 않는다. 개별 파일은 교체되므로 전체 빌드 실패 시 새 환경을 다시 만든다.

- CPython 3.15.3의 ssl.py와 http/client.py는 공식 3.15 수정본과 교체하고 교체 전후 해시를 검사한다. Docker에도 이 두 모듈을 적용한다.
- SQLite 3.55.0 소스에 3504ed01, 028c36f0, 2e21a28e, 2f98790d 순으로 공식 변경 중 FTS5 C 및 헤더 파일만 적용한다. 로드 경로, 해시, FTS5 검색과 무결성을 확인한다. 별도 Docker에서는 SQLite 사용 차단을 유지한다.
- GNU Binutils 2.47의 GNU ld만 빌드해 프로젝트 링커를 교체한다. 전체 운영체제 도구를 바꾸지 않는다. 공식 체크섬은 [GNU 공지](https://sourceware.org/pipermail/binutils/2026-July/150449.html)와 대조했다.

원본 Conda 메타데이터를 유지한다. 따라서 Grype의 버전 탐지 건수에는 소스 수정이 반영되지 않는다. 환경을 재설치하거나 업데이트하면 빌드와 검증을 다시 실행해야 한다. 다른 버전으로 변경되면 기존 수정 판정을 자동 승계하지 않는다.

메일의 counts는 검사한 10건 중 소스 수정 확인 수와 추가 확인 수이다. Gmail 발송 성공·실패 수는 실제 발송 결과를 기준으로 별도 확인한다.

## 기존 23건을 다시 확인하는 방법

[재검증 표](../security-reports/installed/baseline.md)는 패키지와 CVE를 한 쌍으로 추적한다. 원본 탐지 유무와 설치 판정을 분리한다. 등록 범위와 수정 커밋은 [CVE 등록 기록](https://github.com/CVEProject/cvelistV5)과 [패치별 링크](patch-cycle.md)를 참고한다. 이전 빌드의 판정을 새 버전에 자동 승계하지 않는다.

- libzlib은 [conda-forge 배포 파일](https://conda.anaconda.org/conda-forge/linux-64/libzlib-1.3.2-hc0fcb76_4.conda)의 CVE-2026-85091 패치와 info/paths.json을 기준으로 삼는다. 프로젝트의 libz.so.1이 실제로 매핑되어 있는지 확인하고 SHA-256과 실행 버전, 압축·복원 결과를 검사한다.
- util-linux의 mount 관련 경고는 프로젝트 내 mount 명령과 libmount.so 계열 파일이 모두 없을 때만 적용 대상에서 제외한다. 호스트의 시스템 도구는 별도 점검 대상이다.
- 통합 검사에서 README의 scan 표시 사이만 다시 쓴다. 소스 커밋과 실행 번호가 일치해야 한다. 기능별 표에는 검사한 커밋에서 해당 경로를 마지막으로 변경한 커밋을 연결한다. 자동 생성된 보고서와 잠금 파일 변경은 기능 변경에 포함하지 않는다.
