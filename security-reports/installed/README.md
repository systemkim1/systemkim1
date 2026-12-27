# 설치 패키지 검사

대상 커밋 `d0ac749b5944965c832126dec94fddfa80240de8`

- Python 배포 패키지 79개 중 Trivy 확인 79개
- Conda 설치 기록 45개 (Python 배포 패키지와 일부 중복)
- Grype 제출 29개 중 CPE 매핑 19개
- 도구 탐지 37건 (중복 제거 전)

## 추가 확인 대상

상위 프로젝트 버전 매칭은 Conda 빌드별 패치를 반영하지 않을 수 있습니다.
아래 항목은 일반 패키지 식별자로 제출했으며 신뢰할 만한 CPE 매핑이 없습니다.

_openmp_mutex, _python_abi3_support, ca-certificates, cpython, exceptiongroup, libpython, python-gil, python_abi, tomli, tzdata

[설치 목록](inventory.json) · [탐지 내역](findings.json)
