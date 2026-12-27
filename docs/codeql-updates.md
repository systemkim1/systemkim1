# 소스 검사와 업데이트

[CodeQL 실행 기록](https://github.com/systemkim1/systemkim1/actions/workflows/codeql.yml) · [보안 경고](https://github.com/systemkim1/systemkim1/security/code-scanning) · [업데이트 PR](https://github.com/systemkim1/systemkim1/pulls?q=is%3Apr+author%3Aapp%2Fdependabot)

## 검사 범위

main 푸시, main 대상 PR, 매주 금요일 05시 28분(한국 시간), 수동 실행 시 Actions 워크플로, Python, JavaScript/TypeScript를 각각 분석한다. 각 작업의 요약에는 해당 실행에서 생성한 SARIF 결과 수가 표시된다. 코드 스캐닝 화면의 미해결 경고 수와 다를 수 있다. 기본 브랜치와 PR 간의 차이, 기존 경고 및 처리 상태도 확인한다.

셸 스크립트는 별도로 bash 문법 검사와 Semgrep 대상에 포함된다. 패키지는 기존 Trivy·Grype 검사 결과를 확인한다. CodeQL 성공은 보안 경고가 없다는 의미가 아니다. PDF·압축 파일·바이너리의 내용까지 분석하는 구성은 아니다.

## 버전 업데이트

매주 월요일 한국 시간 09시부터 10분 간격으로 Dependabot이 GitHub Actions, pip, Conda, Docker 업데이트를 확인하도록 설정했다. 변경은 PR로 검토하고 테스트와 코드 스캔 결과를 확인한 뒤 병합한다. 자동 병합은 설정하지 않았다. 버전 고정 정책과 다중 파일의 Python 버전, 빌드별 패치 및 해시를 함께 확인한다. Conda 잠금 파일은 별도 설치 검사 후 갱신한다.

CI는 기존 소스를 다시 생성하지 않는다. main의 성공한 보안 작업은 보고서와 잠금 파일만 게시한다. Actions 참조를 바꾸면 `gh actions-lock --no-narrow` 및 `gh actions-lock --verify-local`로 검증한 후 두 잠금 파일이 일치하는지 확인한다.

## 로컬 소스 가져오기

저장소 루트의 Bash에서 `bash scripts/upgrade_all.sh --source`를 실행한다. origin이 신뢰하는 저장소를 가리키는지 먼저 확인한다. 로컬 main에 변경 사항이 없고 원격으로 빠르게 이동할 수 있을 때만 갱신한다. 이 옵션은 패키지를 설치하지 않는다. 옵션 없이 실행하면 기존 환경의 패키지를 갱신하므로 별도 개발 환경에서 사용한다.
