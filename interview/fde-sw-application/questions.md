# FDE SW Application 사전 질문

## Q01 AI 도구가 틀렸을 때의 경험

AI 도구(Claude Code, Cursor, Copilot 등)로 코드를 작성하거나 코드베이스를 분석하다가, AI가 제안한 결과가 실제로는 틀리거나 의도와 어긋났던 경험을 한 가지만 구체적으로 적어주십시오.

- 어떤 단서로 틀렸다고 의심했나요?
- 그 의심을 어떻게 검증했나요?
- 어떻게 수정해서 해결했나요?
- 이 경험 이후 AI 도구 사용 방식에서 무엇이 바뀌었나요?

## Q02 본인이 작성한 코드 한 부분과 설계 근거

최근 1년 안에 본인이 작성한 코드 중 가장 자신 있는 부분 한 곳을 골라 적정량 첨부하고 다음을 적어주십시오. AI의 도움을 받은 코드도 괜찮습니다.

- 어떤 문제를 해결하기 위한 코드인가요?
- 왜 이 설계를 택했고, 검토했지만 채택하지 않은 다른 선택지는 무엇이었나요?
- 지금 다시 작성한다면 바꿀 부분이 있나요?

원문 안내: Python 외 언어 허용, 회사 비밀 코드의 변수명 변경 허용.

## Q03 Linux/Unix 사용 중 들었던 의문

Linux/Unix 서버를 실제로 운영하거나 트러블슈팅해보셨다면, 사용 중 동작 이유에 의문이 들었던 부분 한 가지를 적어주십시오.

- 어떤 동작이 의문이었나요?
- 본인 가설은 어떤가요? 커널, 시스템, 도구의 동작에 대한 추정을 포함해 주세요.
- 그 추정을 어떻게 검증했나요? 또는 어떻게 검증할 수 있을까요?

원문 예시 영역:

- signal handling, OOM kill, zombie 및 orphan 프로세스
- 파일시스템 캐시와 disk I/O 동작 차이
- TCP retransmit, conntrack, ephemeral port 고갈
- cgroup, namespace, 컨테이너 자원 격리
- 같은 작업에서 명령별 속도 차이
- exec와 subshell, signal propagation, IFS, glob 등 shell 동작

## Q04 Cloud / k8s / Database / Storage 운영과 배포 경험

소프트웨어 운영과 배포에 대한 경험을 자유롭게 작성해 주십시오.

## Q05 Forward Deployed Software Engineer 직무 관련 본인의 장점

Forward Deployed Software Engineer 직무와 관련한 본인의 장점을 자유롭게 작성해 주십시오.

## Q06 Coding Agent 사용 중 들었던 의문

최근 Claude Code, Cursor, GitHub Copilot, Aider 등 Coding Agent를 실제로 사용했다면, 내부 동작에 의문이 들었던 부분 한 가지를 적어주십시오.

- 어떤 동작이 의문이었나요?
- 본인 가설은 어떤가요? 내부 동작에 대한 추정을 포함해 주세요.
- 그 추정을 어떻게 검증했나요? 또는 어떻게 검증할 수 있을까요?

원문 예시 영역:

- context window 관리: auto-compact, system reminder, prompt cache
- Agent의 작업 완료 판단 기준
- Tool 정의의 LLM 입력 주입과 인자 생성
- 도구 실행 실패 또는 권한 거부 시 재시도 결정
- Subagent 생성 시 컨텍스트 격리와 전달
- 같은 prompt에 대한 응답 차이

## Q07 Agent Tool Call 내부 메커니즘

Claude 또는 다른 LLM이 Tool/Function Call을 할 때, 사용자 입력 시점부터 도구 실행 결과가 다시 LLM에 들어가기까지 어떤 일이 일어난다고 이해하는지 본인이 아는 만큼 적어주십시오.

- LLM 입력의 합성 구조: system prompt, tool 정의, 대화, tool result의 결합
- 이번 턴의 tool call 결정과 일반 텍스트 생성의 구분
- 한 턴에서 여러 tool call을 병렬로 호출하는 방식과 모델별 제약
- tool_use와 tool_result 라운드의 인지: 다음 턴 입력 구조 관점

원문 안내: 가능하다면 검색이나 AI 도움 없이 작성, 모르는 부분은 솔직히 기재.
