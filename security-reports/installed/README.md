# 설치 패키지 검사

대상 커밋 `cfcb1dce020d03705b20adb2bea31c275eab892b`

- Python 배포 패키지 23개 중 Trivy 확인 23개
- Conda 설치 기록 43개 (Python 배포 패키지와 일부 중복)
- Grype 제출 25개 중 CPE 매핑 16개
- 도구 탐지 23건 (중복 제거 전)

[환경별 개별 검토표](review.md) · [판정 데이터](review.json)

## CPE 매핑 한계와 보완 검증

[설치 환경 검사 근거](component-checks.json) · [37건 검토표](../../docs/security-review.md)

상위 프로젝트 버전 매칭은 Conda 빌드별 패치를 반영하지 않을 수 있습니다.
아래 항목은 일반 패키지 식별자로 제출했으며 신뢰할 만한 CPE 매핑이 없습니다.

_openmp_mutex, _python_abi3_support, ca-certificates, cpython, libedit, libmpdec, python-gil, python_abi, tzdata

[설치 목록](inventory.json) · [탐지 내역](findings.json)
