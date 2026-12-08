# checklist — ai-plan-docs-refresh

> **상태: 확인 대기** · 시작 2026-12-08
>
> 이어받는 법 — ① 아래 "지금 상태" 를 읽는다. ② `git log` · `git status` 와 대조해 이 파일과 어긋난 곳을 먼저 고친다. ③ "다음 할 일" 부터 한다.
> 항목을 끝내면 바로 체크하고 근거(돌린 명령과 결과, 커밋)를 그 줄에 남긴다. 확인하지 않은 것은 체크하지 않는다.
> 계획과 다르게 가야 하면 spec.md 를 먼저 고치고, 이유를 context.md 의 결정 기록에 덧붙인다.
> 상태 값: 초안 → 진행 중 → 확인 대기 → 완료 (또는 중단)

## 지금 상태

- 다음 할 일: 없음 — 사용자가 결과를 보고 마감해도 된다고 하면 상태를 `완료` 로 바꾸고 `마감` 을 채운다
- 막힌 것: 없음
- 마지막 확인: 2026-12-08 `./bin/test-all.sh` → 시험 파일 18개 중 통과 18, 실패 0

## 할 일

### 1. 템플릿과 도구 — 끝나면: `./bin/test-all.sh plans` 가 통과한다

- [x] `templates/spec.md` · `context.md` · `checklist.md` 쓰기 — 근거: `plans.py new` 로 만든 뼈대에 `{{` 가 남지 않고 체크박스가 0개로 세어짐 (시험 `NewTest` 2개)
- [x] `bin/plans.py` (`list` · `status` · `new`) 쓰기 — 근거: 이 저장소에서 `plans.py list --all` → 폴더 8개 표, 종료 코드 0
- [x] `bin/plans.test.py` 쓰기 — 근거: `python3 -I skills/ai-plan-docs/bin/plans.test.py` → 32개 통과 (3.14.2 와 `/usr/bin/python3` 3.9.6 둘 다). 코드를 한 군데씩 망가뜨린 13가지를 모두 잡음

### 2. 스킬 본문과 근거 — 끝나면: frontmatter 가 YAML 로 읽히고 description 이 1,536자 이하다

- [x] `SKILL.md` 다시 쓰기 (자동 스킬 형태, 가드레일, 원칙, 절차) — 근거: `ruby -ryaml` 로 읽힘, 키 6개가 모두 하이픈 표기, description 545자, 파일 163줄 (전 235줄)
- [x] `docs/redesign-2026-12.md` 쓰기 (무엇을 왜 바꿨나, 출처와 실측) — 근거: 인용문은 받아 둔 원문과, 숫자는 저장해 둔 집계와 다시 대조함. 글 제목 1건을 바로잡음

### 3. 따라 고칠 곳 — 끝나면: `./bin/test-all.sh` 전체가 통과한다

- [x] `AGENTS.md` — 자동 스킬 표 한 줄, `ai-plan-docs 를 자동으로 둔 이유` 절 — 근거: `grep -c '^| \`ai-plan-docs\`' AGENTS.md` → 1
- [x] `README.md` — 자동 스킬 목록과 스킬 표 — 근거: 자동 스킬 여섯 개로 고침, 표의 `ai-plan-docs` 줄 고침 (`git diff README.md`)
- [x] `skills/jjw-app-init/bin/scaffold.py` 의 `docs/plans/README.md` 문구, 그 스킬 `SKILL.md` 의 관계 문장 — 근거: `scaffold.test.py` 21개 통과
- [x] `./bin/install.sh` 다시 돌리기 — 근거: `skills/ai-plan-docs/agents/openai.yaml` 의 `allow_implicit_invocation` 이 `false` → `true`

## 검증 — spec.md 완료 조건

- [x] D1 — 근거: `grep allow_implicit_invocation skills/ai-plan-docs/agents/openai.yaml` → `true`, `AGENTS.md` 자동 스킬 표에 `ai-plan-docs` 줄 1개
- [x] D2 — 근거: `./bin/test-all.sh` → 시험 파일 18개 중 통과 18, 실패 0 (`plans.test.py` 32개 포함)
- [x] D3 — 근거: `plans.py new ai-plan-docs-refresh` → "이미 있어서 건드리지 않았어", 종료 코드 3, 앞뒤 `git status --short` 가 같음
- [x] D4 — 근거: 이 저장소 `list --all` 종료 코드 0 (`plan.md` 한 파일 5, 예전 세 파일 2, 새 형식 1). 한글 파일 이름 형식이 있는 다른 저장소 2곳과 예전 형식 27개가 쌓인 저장소 1곳에서도 종료 코드 0 과 표
- [x] D5 — 근거: `YAML.safe_load` 통과, description 545자, 저장소 최상위에서 `claude plugin validate .` → "Validation passed" (Claude Code 2.1.339). 같이 나온 지적은 LICENSE · 아이콘 · manifest 로, 이 스킬과 무관하다
- [x] D6 — 근거: `plans.py status ai-plan-docs-refresh` → 완료 조건 D1~D7 을 모두 찾고 "눈여겨볼 것" 없음
- [x] D7 — 근거: `claude -p` 시험 세션 (Opus 5.5, 권한 모드 `dontAsk`, `Skill` 만 허용). "남은 계획 뭐 있어?" → `Skill(ai-plan-docs)` 뒤 `plans.py list` 1번 · `status` 2번, 거부 0건. 오타 질문 → Skill 호출 없음. 이메일 알림 기능 요청 → `Skill(ai-plan-docs)` 호출, `plans.py new` 와 Write 는 미리 허용하지 않은 대로 거부됨

## 사람이 확인할 것

없음

## 미룬 것

- 실제 사용에서 스킬이 엉뚱하게 불리거나 불려야 할 때 안 불리는 비율 재기 — 시험 세션 셋은 "이런 요청에는 불리고 이런 요청에는 안 불린다" 의 예만 보여준다. 며칠 써 봐야 알 수 있다.
- 이미 `jjw-app-init` 을 돌린 다른 저장소의 `docs/plans/README.md` 를 새 문구로 바꾸기 — `scaffold.py` 는 있는 파일을 덮어쓰지 않고, 다른 저장소는 이 작업의 범위가 아니다.
- `AGENTS.md` 의 "Claude Code 가 인식하는 SKILL.md frontmatter 키 (2.1.251 기준)" 목록 갱신 — 2.1.339 문서에는 키가 더 있지만(`when_to_use` · `model` · `context` · `hooks` 등) 이 작업의 범위가 아니다.

## 마감

- 결과:
- 목표와 달라진 점:
- 남은 일:
- 오래 남길 것:
