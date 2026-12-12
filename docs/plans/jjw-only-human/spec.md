# spec — jjw-only-human

## 목표

AI 가 작업 중 **사람만 해야 하는 일**을 만났을 때, 우회하거나 멈춰 서 있지 않는다. 그 앞까지 준비하고, 사람에게 정확히 넘기고, 끝난 뒤 확인하게 한다. 무엇이 그런 일인지는 사용자의 감이 아니라 근본 이유(법·약관·OS 설계·안전 연구)로 판정하고, 그 근거를 스킬 안에 남긴다.

## 범위

- 포함:
  - `skills/jjw-only-human/` 새 스킬
    - SKILL.md: 언제 불리나, 판정 기준, 넘기는 절차, 목록 관리
    - `references/catalog.md`: 목록
    - `references/foundations.md`: 근거와 출처
    - `bin/catalog.py`: 목록 찾기와 점검, 시험 포함
  - README 표, AGENTS.md 자동 스킬 표·이유, `install.sh` 로 로컬 설치
- 제외:
  - 다른 스킬의 가드레일을 이 목록으로 옮기기. 그 스킬의 맥락에 있어야 지켜진다. 이 목록은 그 가드레일을 가리키기만 한다.
  - 훅으로 기계적 차단. "사람만 할 일" 은 명령 문자열만 보고 가리기 어렵다. 명령 모양으로 막을 수 있는 건 `ai-mistake-log` 의 `bash-guard` 가 맡는다.
  - 사용자의 계정·기기·호스트 이름. 공개 저장소다. 개인 항목은 저장소 밖 로컬 파일에 둔다.

## 완료 조건

- D1. 스킬 파일이 있고 frontmatter 가 AGENTS.md 규칙을 지킨다 — 확인: `./bin/install.sh --check` 에 `jjw-only-human` 이 `이미 연결됨`, `agents/openai.yaml` 의 정책이 frontmatter 와 맞음
- D2. 판정 기준이 근거에서 나왔고 출처가 있다 — 확인: `references/foundations.md` 의 각 근거에 주소와 확인일이 있고, 판정 기준마다 근거 번호가 붙어 있음
- D3. 목록 항목이 정해진 형식을 지키고, 오래된 항목을 찾을 수 있다 — 확인: `bin/catalog.py check` 종료 코드 0, `catalog.py stale` 이 확인일 기준으로 다시 볼 항목을 보여 줌
- D4. 사용자의 실제 사례가 초기 목록에 들어 있다 — 확인: 요청에 든 6개 사례(OAuth 동의·로그인, 폰 잠금 해제·앱 삭제, 권한 승인 창, 공개 배포 결정, 비밀번호·키 입력, 실기기 눈 확인)가 `catalog.py find` 로 각각 찾아짐
- D5. 시험이 통과한다 — 확인: `./bin/test-all.sh` 실패 0
- D6. 공개 저장소에 식별 정보가 없다 — 확인: 새 파일에서 계정·호스트·기기·이메일 패턴 grep 결과 없음
- D7. 커밋·푸시와 로컬 설치 — 확인: `git status -sb` 가 `main...origin/main`, `~/.claude/skills/jjw-only-human` 과 `~/.codex/skills/jjw-only-human` 링크가 있음

## 바뀌면 안 되는 것

- 다른 스킬의 SKILL.md 와 가드레일
- `install.sh` 의 동작
- `./bin/test-all.sh` 의 기존 시험 결과

## 정해 둔 것

- 스킬 이름: `jjw-only-human` (사용자 지정)
- 개인 항목 파일: `~/.claude/only-human.local.md`. 형식은 catalog.md 와 같다. `catalog.py` 가 둘 다 읽고, 위치는 환경변수 `ONLY_HUMAN_LOCAL` 로 바꿀 수 있다.
- 항목 형식·분류 축·넘기는 절차는 조사 결과로 정한다. 정한 내용과 이유는 context.md 결정 기록에 둔다.

## 미정

없음 (자동·수동 여부도 AI 가 정하고 context.md 에 이유를 남긴다)
