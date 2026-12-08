# spec — ai-plan-docs-refresh

## 목표

`ai-plan-docs` 스킬을 2026-12 기준의 계획 문서 관행과, 이 맥에 쌓인 계획 폴더의 실제 사용 모습에 맞춰 고친다. 고친 뒤에는 다음 셋이 된다.

1. 계획을 쓰거나 이어갈 때 AI 가 이 스킬을 스스로 읽는다.
2. 완료 조건이 "끝 상태 + 확인 방법" 으로 적히고, 체크는 근거와 함께 한 곳에서만 한다.
3. 열린 계획이 어디까지 됐는지를 손으로 적지 않고 도구가 센다.

## 범위

- 포함:
  - `skills/ai-plan-docs/` — `SKILL.md` 다시 쓰기, `templates/` 세 파일, `bin/plans.py` 와 시험, 근거 문서 `docs/redesign-2026-12.md`
  - 자동 스킬 전환에 따라 고칠 `AGENTS.md`, `README.md`
  - `skills/jjw-app-init/bin/scaffold.py` 가 새 프로젝트에 넣는 `docs/plans/README.md` 문구와, 그 스킬 `SKILL.md` 의 관계 문장
- 제외:
  - 이미 쌓인 계획 폴더를 새 형식으로 옮기기 — 끝난 기록은 고쳐서 얻는 게 없고, 진행 중인 계획은 형식이 중간에 바뀌면 이어받는 쪽이 헷갈린다.
  - `jjw-app-init` 을 이미 돌린 다른 저장소의 `docs/plans/README.md` — `scaffold.py` 는 있는 파일을 덮어쓰지 않고, 다른 저장소는 이 작업의 범위가 아니다.
  - `jjw-ai-interview-decision` 의 문서 네 개 — 세 파일의 이름과 역할이 그대로라 그쪽 대응 표가 그대로 맞는다.

## 완료 조건

- D1. 스킬이 자동 스킬로 등록돼 있다 — 확인: `./bin/install.sh` 를 돌린 뒤 `grep allow_implicit_invocation skills/ai-plan-docs/agents/openai.yaml` → `true`, `AGENTS.md` 자동 스킬 표에 `ai-plan-docs` 줄이 있다.
- D2. `plans.py` 의 `list` · `status` · `new` 가 시험을 통과하고 다른 스킬의 시험이 깨지지 않는다 — 확인: `./bin/test-all.sh` → 실패 0.
- D3. `plans.py new` 가 이미 있는 폴더를 덮어쓰지 않는다 — 확인: 이 저장소에서 `plans.py new ai-plan-docs-refresh` → 종료 코드 3, `git status` 에 변화 없음.
- D4. `plans.py list` · `status` 가 예전 형식 폴더에서도 죽지 않고 센다 — 확인: 이 저장소의 `docs/plans` (한 파일짜리 `plan.md` 와 예전 세 파일 형식이 섞여 있다)와, 한글 파일 이름 형식이 있는 다른 저장소에서 `list --all` → 종료 코드 0 과 표.
- D5. `SKILL.md` frontmatter 가 읽힌다 — 확인: YAML 파서로 읽어 키가 `AGENTS.md` 의 하이픈 표기와 일치, `description` 이 1,536자 이하, `claude plugin validate` 오류 없음.
- D6. 이 계획 폴더 자체가 새 형식으로 쓰였고 도구가 읽는다 — 확인: `plans.py status ai-plan-docs-refresh` → D1~D7 을 모두 찾고 "눈여겨볼 것" 에 형식 오류가 없다.
- D7. 새 세션에서 계획 관련 요청에 스킬이 불리고, 무관한 요청에는 안 불린다 — 확인: 계획 폴더 두 개와 "계획을 먼저 쓴다" 규칙이 있는 임시 저장소에서 `claude -p` 시험 세션 셋을 돌린다. 현황 질문과 여러 단계짜리 작업 요청에는 `Skill(ai-plan-docs)` 호출이 있고, 오타 질문에는 없다. 현황 질문에서는 `plans.py list` · `status` 가 권한 거부 없이 돈다.

## 바뀌면 안 되는 것

- 세 파일의 이름(`spec.md` · `context.md` · `checklist.md`)과 위치(`docs/plans/<slug>/`).
- `plans.py new` 말고는 어떤 명령도 파일을 쓰지 않는다.
- 다른 스킬의 시험 결과.

## 정해 둔 것

- 템플릿은 `skills/ai-plan-docs/templates/{spec,context,checklist}.md` 에 두고, `plans.py new` 가 `{{slug}}` 와 `{{today}}` 만 바꿔 복사한다. 채울 때 지울 안내는 `<!-- 안내: … -->` 주석으로 적는다.
- 상태는 `checklist.md` 첫머리 한 줄에만 적는다: `> **상태: <값>** · 시작 <날짜>`. 값은 `초안` · `진행 중` · `확인 대기` · `완료` · `중단`.
- 완료 조건 번호는 `D<숫자>` 이고 `spec.md` 의 `## 완료 조건` 에 `- D1. …` 로 적는다. `checklist.md` 에서는 `## 검증` 또는 `## 사람이 확인할 것` 아래 `- [ ] D1 — …` 로 받는다.
- `plans.py` 종료 코드: 0 정상 · 2 인자 오류(잘못된 slug 포함) · 3 대상이 없거나(`list`·`status`) 이미 있음(`new`) · 4 템플릿 없음.
- `plans.py` 는 Python 3.9 에서 도는 표준 라이브러리만 쓴다 (`/usr/bin/python3` 이 3.9.6).
- `SKILL.md` 의 `allowed-tools` 는 `Read` · `Glob` · `Grep` 과 `plans.py list` · `plans.py status` 만 미리 허용한다. 규칙과 본문 양쪽에 `${CLAUDE_SKILL_DIR}` 를 써서 본문이 시키는 명령과 규칙이 글자 그대로 맞게 한다.

## 미정

없음
