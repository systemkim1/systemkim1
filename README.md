# systemkim1의 잡동사니

**서버를 돌보고 코드를 고치며, 같은 문제가 생겼을 때 다시 펼쳐 보는 기술 블로그입니다.**

[블로그 홈](https://systemkim1.github.io/systemkim1/) · [보안 대시보드](https://systemkim1.github.io/systemkim1/security/report/) · [IT 취업공고 모음집](jobs/README.md) · [개발 노트](#개발-노트) · [프로젝트 둘러보기](#프로젝트-둘러보기) · [전체 저장소](https://github.com/systemkim1?tab=repositories)

안녕하세요, **systemkim1**입니다. 서버 운영과 백업에 관심이 많고, 반복해서 확인하는 일은 Python과 GitHub Actions로 자동화하고 있습니다.

‘잡동사니’라는 이름을 붙인 건 사소해 보이는 기록이 나중에 가장 쓸모 있을 때가 많아서입니다. 한 줄짜리 오류 메시지에서 시작해 원인과 수정 방법, 다시 같은 문제가 생기지 않는지 확인한 과정까지 기록합니다.

## 어디부터 읽을까요?

| 관심사 | 바로가기 |
|---|---|
| IT 취업 준비 | [신입·경력무관 공고](jobs/README.md#신입-지원-가능) · [경력직 공고](jobs/README.md#경력직) · [전체 목록 CSV](jobs/jobs.csv) |
| 정보보안기사 공부 | [개념서](https://systemkim1.github.io/systemkim1/#study) · [과목별 개념신문](https://systemkim1.github.io/systemkim1/#papers) · [실기 보강편](https://systemkim1.github.io/systemkim1/#practice) |
| 보안 공지 따라가기 | [실제 악용 사례와 대응](https://systemkim1.github.io/systemkim1/security/#priority) · [보안 공지와 버전 확인](https://systemkim1.github.io/systemkim1/security/) |
| 설치된 패키지 확인 | [기존 23건 재검증](security-reports/installed/baseline.md) · [전체 경고와 판정](security-reports/installed/review.md) · [소스 패치 재설치](docs/source-fixes.md) |
| 운영과 신고 | [보안 운영 원칙](SECURITY.md) · [실제 악용 목록 대조](security-reports/summary/KEV_MATCHES.md) · [보안 점검 기록](#보안-점검-기록) |

## 최근 점검과 개발 현황

통합 검사가 끝나면 아래 표를 갱신합니다. 대상은 GitHub Actions에서 구성한 Linux x86-64 프로젝트 환경입니다. 미탐지만으로 수정 완료를 판정하지 않습니다.

<!-- scan:start -->
**2027-01-01 20:28 KST** · [실행 기록](https://github.com/systemkim1/systemkim1/actions/runs/53131629796) · [검사한 소스](https://github.com/systemkim1/systemkim1/tree/442543a322c800b34a9552d21bd10cb64dec3138)

| 검사 범위 | 결과 |
|---|---|
| 전체 원본 경고 | 23건 · 고유 CVE 22개 · KEV 일치 0개 |
| 직전 검사 대비 | 신규 0건 · 재검사 미탐지 0건 |
| 전체 경고 중 추가 확인 | 0건 |
| 기존 23건의 수정 근거 | 소스 패치 10건 · 배포판 패치 1건 |
| 기존 23건의 적용 범위 | 영향 버전 밖 6건 · 대상 구성 없음 6건 · 추가 확인 0건 |

Conda 설치 기록은 Python 3.15.3, SQLite 3.55.0, ld 2.46.1, libzlib 1.3.2입니다.
프로젝트에서 교체한 파일은 [실제 실행 근거](security-reports/installed/component-checks.json)에서 확인할 수 있습니다.

### 기능별 최근 변경

| 영역 | 커밋 날짜 | 코드 비교 |
|---|---|---|
| Python 서버와 API | 2026-12-30 | [변경 내용 18696cb](https://github.com/systemkim1/systemkim1/commit/18696cb8b256d546471acae6fc1ff8e6a1fcf852) |
| 홈페이지와 보안 보고서 | 2027-01-01 | [변경 내용 6fbecbb](https://github.com/systemkim1/systemkim1/commit/6fbecbbb9c4c53560a02933362822f6c8fb31cac) |
| 설치·패치와 의존성 | 2027-01-01 | [변경 내용 6130e8e](https://github.com/systemkim1/systemkim1/commit/6130e8e585fd0426669e382db25d404deea25e30) |
| 검사·자동화 | 2027-01-01 | [변경 내용 6fbecbb](https://github.com/systemkim1/systemkim1/commit/6fbecbbb9c4c53560a02933362822f6c8fb31cac) |
| 테스트 | 2027-01-01 | [변경 내용 6fbecbb](https://github.com/systemkim1/systemkim1/commit/6fbecbbb9c4c53560a02933362822f6c8fb31cac) |
| 문서 | 2027-01-01 | [변경 내용 0ad9c5a](https://github.com/systemkim1/systemkim1/commit/0ad9c5af7558b1f585e35a337c4125e0e3cfb59a) |
<!-- scan:end -->

## 개발 노트

### 01 · 테스트가 하나도 실패하지 않았는데 왜 빌드는 실패했을까?

로그의 마지막 줄은 `exit code 5`였습니다. 그 위에서 단서를 찾았습니다.

```text
collected 0 items
no tests ran
```

pytest가 실행할 테스트를 하나도 찾지 못했습니다. 그래서 [대시보드 테스트](https://github.com/systemkim1/systemkim1/blob/main/tests/test_dashboard.py)를 만들었습니다. 테스트는 임시 포트에서 서버를 띄우고, `/api/health`가 정상 상태를 반환하는지, 첫 화면이 HTML로 열리는지 확인합니다. 검사가 끝나면 서버도 종료합니다.

이제 실행 결과를 볼 때는 성공 표시와 함께 **테스트가 몇 건 실행됐는지** 확인합니다.

[실패한 실행 기록](https://github.com/systemkim1/systemkim1/actions/runs/51715925404) → [수정한 코드](https://github.com/systemkim1/systemkim1/commit/e7eb1447e861008ca204b41b9db080fbee67d833) → [통과한 실행 기록](https://github.com/systemkim1/systemkim1/actions/runs/52084944912)

### 02 · Python은 설치됐는데 Conda 작업만 실패한 이유

Conda 작업은 패키지를 설치하기도 전에 멈췄습니다. 워크플로가 `Python 2.9`를 요청하고 있었기 때문입니다. 프로젝트의 [환경 설정 파일](https://github.com/systemkim1/systemkim1/blob/main/environment.yml)에는 당시 Python 3.12가 지정돼 있었습니다.

Conda 작업이 이 파일을 읽어 환경을 만들도록 바꿨습니다. Python 3.15 작업과 Conda 작업은 같은 테스트를 실행하므로, 한쪽에서만 문제가 생기면 환경 차이부터 살펴볼 수 있습니다.

[Conda 설정 보기](https://github.com/systemkim1/systemkim1/blob/main/.github/workflows/python-package-conda.yml) · [Python 설정 보기](https://github.com/systemkim1/systemkim1/blob/main/.github/workflows/python-app.yml)

### 03 · 자동화가 성공했는데 파일은 왜 없을까?

보안 검사에 초록색 체크가 떴지만 `actions.lock`은 저장소에 없었습니다. 로그를 다시 읽어 보니 파일 생성은 성공했고, 마지막에 GitHub가 워크플로 폴더로의 푸시를 거부했습니다.

지금은 [검증된 사본](https://github.com/systemkim1/systemkim1/blob/main/lockfiles/actions.lock)을 먼저 저장한 뒤 [GitHub가 사용하는 원본](https://github.com/systemkim1/systemkim1/blob/main/.github/workflows/actions.lock)과 비교합니다. 두 파일이 같으면 쓰기 작업을 건너뜁니다. 다르면 원본을 갱신할 별도 권한이 필요합니다.

이 일을 겪고 나서 자동화의 마지막 단계에는 **결과물이 필요한 위치에 실제로 저장됐는지** 확인하는 절차를 넣었습니다.

### 04 · 패치를 적용해도 경고가 남는 이유

패키지 목록에는 원래 버전이 남아 있어도 실행 중인 프로그램이 불러온 파일은 달라질 수 있습니다. 그래서 원본 경고를 보존하고 Python 모듈의 해시, SQLite의 로드 경로와 검색 결과, 링커의 실제 버전, zlib의 압축·복원 결과를 따로 확인합니다.

[설치 근거 보기](security-reports/installed/component-checks.json) · [판정 코드](conda/review_matches.py) · [소개 자동 갱신 코드](scripts/profile_update.py)

## 프로젝트 둘러보기

이 저장소에서는 **보안 점검 결과를 모아 보여 주는 Python 대시보드**를 만들고 있습니다. 화면에 표시된 숫자가 어디에서 왔는지 궁금하다면 아래 순서로 따라가 보세요.

| 순서 | 살펴볼 내용 | 관련 코드 |
| --- | --- | --- |
| 1. 수집 | 보안 검사 도구를 언제, 어떤 순서로 실행할까? | [GitHub Actions 워크플로](https://github.com/systemkim1/systemkim1/blob/main/.github/workflows/synopsys-io.yml) |
| 2. 집계 | 도구마다 형식이 다른 결과를 어떻게 합칠까? | [보고서 집계 스크립트](https://github.com/systemkim1/systemkim1/blob/main/scripts/aggregate_security_reports.py) |
| 3. 비교 | 이전 점검에서 사라진 항목과 새로 생긴 항목은 무엇일까? | [점검 결과 비교 코드](https://github.com/systemkim1/systemkim1/blob/main/scripts/compare_snapshots.py) |
| 4. 표시 | 같은 결과를 웹 화면과 JSON API로 어떻게 제공할까? | [Python 서버](https://github.com/systemkim1/systemkim1/blob/main/app/server.py) |
| 5. 공개 | 검사한 커밋과 실행 번호를 대조하고 공개할 정보만 추립니다. | [대시보드 생성 코드](app/overview.py) |

## 보안 점검 기록

- **[최신 보고서](https://github.com/systemkim1/systemkim1/blob/main/security-reports/summary/SECURITY_REPORT.md)** · 검사 시점과 대상 커밋, 심각도별 탐지 결과를 확인합니다.
- **[지난 보고서 모음](https://github.com/systemkim1/systemkim1/blob/main/security-reports/INDEX.md)** · 날짜별 결과를 비교합니다. 표의 시각은 UTC 기준입니다.
- **[GitHub Actions 실행 내역](https://github.com/systemkim1/systemkim1/actions)** · 검사 도구가 실제로 실행됐는지, 어느 단계에서 문제가 생겼는지 살펴봅니다.

보고서에 ‘0건’이 표시되면 그날 검사한 파일과 적용한 규칙도 함께 봅니다. 검사 범위가 달라지면 같은 코드에서도 결과가 달라질 수 있습니다.

---

다음에 같은 오류를 검색하다가 이 페이지를 다시 만난다면, 그때의 저에게도, 비슷한 문제를 겪는 분에게도 도움이 되면 좋겠습니다.
