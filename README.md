# systemkim1의 잡동사니

[저장소 보안 점검 대시보드](https://systemkim1.github.io/systemkim1/security/report/) · [보안 운영 원칙](SECURITY.md) · [실제 악용 취약점과 대조](security-reports/summary/KEV_MATCHES.md)

[🏠 블로그 홈](https://systemkim1.github.io/systemkim1/) · [정보보안기사 개념서](https://systemkim1.github.io/systemkim1/#study) · [과목별 개념신문](https://systemkim1.github.io/systemkim1/#papers) · [실기 보강편](https://systemkim1.github.io/systemkim1/#practice)

**서버를 돌보고, 코드를 고치고, 같은 문제를 다시 만났을 때 펼쳐 보는 기술 블로그**

[실제 악용 사례 4건과 대응 절차](https://systemkim1.github.io/systemkim1/security/#priority) · [보안 공지와 버전 확인](https://systemkim1.github.io/systemkim1/security/) · [개발 노트](#개발-노트) · [프로젝트 둘러보기](#프로젝트-둘러보기) · [보안 점검 기록](#보안-점검-기록) · [전체 저장소](https://github.com/systemkim1?tab=repositories)

안녕하세요, **systemkim1**입니다. 서버 운영과 백업에 관심이 많고, 반복해서 확인하는 일은 Python과 GitHub Actions로 하나씩 자동화하고 있습니다.

‘잡동사니’라는 이름을 붙인 건 사소해 보이는 기록이 나중에 가장 쓸모 있을 때가 많아서입니다. 한 줄짜리 오류 메시지, 설정 하나를 바꾼 이유, 수정한 코드가 제대로 동작하는지 확인한 방법을 이곳에 모읍니다.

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

Conda 작업은 패키지를 설치하기도 전에 멈췄습니다. 워크플로가 `Python 2.9`를 요청하고 있었기 때문입니다. 프로젝트의 [환경 설정 파일](https://github.com/systemkim1/systemkim1/blob/main/environment.yml)에는 이미 Python 3.12가 지정돼 있었습니다.

Conda 작업이 이 파일을 읽어 환경을 만들도록 바꿨습니다. Python 3.15 작업과 Conda 작업은 같은 테스트를 실행하므로, 한쪽에서만 문제가 생기면 환경 차이부터 살펴볼 수 있습니다.

[Conda 설정 보기](https://github.com/systemkim1/systemkim1/blob/main/.github/workflows/python-package-conda.yml) · [Python 설정 보기](https://github.com/systemkim1/systemkim1/blob/main/.github/workflows/python-app.yml)

### 03 · 자동화가 성공했는데 파일은 왜 없을까?

보안 검사에 초록색 체크가 떴지만 `actions.lock`은 저장소에 없었습니다. 로그를 다시 읽어 보니 파일 생성은 성공했고, 마지막에 GitHub가 워크플로 폴더로의 푸시를 거부했습니다.

지금은 [검증된 사본](https://github.com/systemkim1/systemkim1/blob/main/lockfiles/actions.lock)을 먼저 저장한 뒤 [GitHub가 사용하는 원본](https://github.com/systemkim1/systemkim1/blob/main/.github/workflows/actions.lock)과 비교합니다. 두 파일이 같으면 쓰기 작업을 건너뜁니다. 다르면 원본을 갱신할 별도 권한이 필요합니다.

이 일을 겪고 나서 자동화의 마지막 단계에는 **결과물이 필요한 위치에 실제로 저장됐는지** 확인하는 절차를 넣었습니다.

## 프로젝트 둘러보기

이 저장소에서는 **보안 점검 결과를 모아 보여 주는 Python 대시보드**를 만들고 있습니다. 화면에 표시된 숫자가 어디에서 왔는지 궁금하다면 아래 순서로 따라가 보세요.

| 순서 | 살펴볼 내용 | 관련 코드 |
| --- | --- | --- |
| 1. 수집 | 보안 검사 도구를 언제, 어떤 순서로 실행할까? | [GitHub Actions 워크플로](https://github.com/systemkim1/systemkim1/blob/main/.github/workflows/synopsys-io.yml) |
| 2. 집계 | 도구마다 형식이 다른 결과를 어떻게 합칠까? | [보고서 집계 스크립트](https://github.com/systemkim1/systemkim1/blob/main/scripts/aggregate_security_reports.py) |
| 3. 비교 | 이전 점검에서 사라진 항목과 새로 생긴 항목은 무엇일까? | [점검 결과 비교 코드](https://github.com/systemkim1/systemkim1/blob/main/scripts/compare_snapshots.py) |
| 4. 표시 | 같은 결과를 웹 화면과 JSON API로 어떻게 제공할까? | [Python 서버](https://github.com/systemkim1/systemkim1/blob/main/app/server.py) |

## 보안 점검 기록

- **[최신 보고서](https://github.com/systemkim1/systemkim1/blob/main/security-reports/summary/SECURITY_REPORT.md)** · 검사 시점과 대상 커밋, 심각도별 탐지 결과를 확인합니다.
- **[지난 보고서 모음](https://github.com/systemkim1/systemkim1/blob/main/security-reports/INDEX.md)** · 날짜별 결과를 비교합니다. 표의 시각은 UTC 기준입니다.
- **[GitHub Actions 실행 내역](https://github.com/systemkim1/systemkim1/actions)** · 검사 도구가 실제로 실행됐는지, 어느 단계에서 문제가 생겼는지 살펴봅니다.

보고서에 ‘0건’이 표시되면 그날 검사한 파일과 적용한 규칙도 함께 봅니다. 검사 범위가 달라지면 같은 코드에서도 결과가 달라질 수 있습니다.

---

다음에 같은 오류를 검색하다가 이 페이지를 다시 만난다면, 그때의 저에게도, 비슷한 문제를 겪는 분에게도 도움이 되면 좋겠습니다.
