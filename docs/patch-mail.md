# 패치 결과 Gmail 알림

main의 통합 보안 작업이 끝나면 patch-mail 작업이 [최근 30회 결과](https://github.com/systemkim1/systemkim1/blob/patch-notifications/outcomes.json)를 기록한다. 수신자와 인증 정보는 저장소에 저장하지 않는다. 공개 저장소에는 이미 공개된 빌드와 CVE 판정, 작업 상태, 실행 번호만 사용한다.

연결된 ChatGPT 예약 작업이 결과를 확인하고 공식 발표와 대조하여 본인 Gmail로 전달한다. 이 저장소만 복제하면 이메일은 발송되지 않는다. Gmail 및 GitHub 연결과 예약 작업이 유지돼야 한다.

- updated는 빌드가 변경된 상태이며 개별 CVE 수정 확인과 구분한다.
- unchanged는 호환 빌드 변경이 없었다는 뜻이다.
- check_failed 및 stale_report는 현재 실행의 검증 결과가 없음을 뜻한다.
- lock_sync_failed는 보고서 게시 후 잠금 파일 동기화에 문제가 발생한 상태다.
- not_detected는 검사기에서 해당 조합을 찾지 못했다는 의미다. 공식 수정 여부를 따로 확인한다.

전체 작업이 시작되지 않거나 강제 취소되면 결과 기록이 없을 수 있다. GitHub Actions 자체의 실패 알림도 유지한다.

## 새 탐지와 Actions 오류

통합 작업은 직전 스냅샷과 비교해 전체 도구의 신규 및 재검사 미탐지 건수를 기록한다. 세부 표본은 방향별 100건까지다. 재검사에서 사라진 항목은 패치 증거와 구분한다.

별도 [모니터](../.github/workflows/mail-monitor.yml)가 주요 작업 종료 시와 매시 7분·37분에 [실행 색인](https://github.com/systemkim1/systemkim1/blob/actions-notifications/events.json)을 갱신한다. 최근 이틀 동안 생성된 실행과 완료 이벤트에서 오류, 취소, 시간 초과, 승인 필요, CodeQL 결과 확인 대상을 모아 150건까지 유지한다. PR 코드를 실행하거나 로그 본문을 색인에 저장하지 않는다.

Gmail 전달은 기존 시간별 예약 작업이 수행한다. 정상 CodeQL 결과는 새로운 경고나 해소가 있을 때만 전달한다. 알림 모니터 자체가 멈추거나 권한이 해제되는 상황에 대비해 GitHub 기본 알림도 유지한다.
