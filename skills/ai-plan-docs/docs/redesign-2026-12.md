# 개편 근거 — ai-plan-docs (2026-12)

> 작성일: 2026-12-08 / 대상: `SKILL.md`, `templates/`, `bin/plans.py`
>
> 아래 숫자와 인용은 모두 2026-12-08 에 명령 출력이나 원문을 직접 보고 적었다. 직접 보지 못한 것은 맨 아래 `확인하지 못한 것` 에 따로 두었고 근거로 쓰지 않았다.

## 한 줄로

스킬의 목적을 "AI 가 대화를 잊어도 이어가게" 에서 **"이어받는 쪽이 끝났는지를 확인할 수 있게"** 로 옮겼다.

2026-09 에 이 스킬을 만들 때의 전제는 "세션이 끝나면 계획이 날아간다" 였다. 지금은 컨텍스트 창이 크고 자동 요약과 세션 이어가기가 있어서 그 문제는 작아졌다. Claude Code 공식 문서도 "컨텍스트 창이 가장 큰 제약이니 공격적으로 관리하라" 를 이제 안 해도 되는 조언으로 분류한다([best practices](https://code.claude.com/docs/en/best-practices.md) 의 `What you can stop doing`). 대신 남은 문제는 둘이다. AI 가 끝났다고 했는데 확인해 보면 안 끝나 있는 것, 그리고 계획 문서가 늘어나 사람이 읽지 못하는 것.

## 실제로 어떻게 쓰이고 있었나

작성자의 맥에서 `docs/plans` 아래 계획 폴더가 있는 저장소 19곳, 계획 폴더 137개를 세었다.

| 본 것 | 숫자 | 읽은 뜻 |
|---|---|---|
| 슬래시로 이 스킬을 부른 횟수 (대화 기록이 남은 2026-11-09 ~ 12-08) | 0번 | 수동 스킬이라 안 읽혔다. 그 사이에도 계획 폴더는 계속 생겼다. 각 프로젝트의 "계획을 먼저 쓴다" 규칙과 `docs/plans/README.md` 만 보고 쓴 것이다 |
| 폴더 구성 | 세 파일(spec · context · checklist) 76, 한글 이름 세 파일 14, checklist + spec 9, `plan.md` 한 파일 5, 그 밖 33 | 형식이 흩어져 있다. 스킬이 안 읽히니 세션마다 형식을 다시 정했다 |
| `checklist.md` 96개의 진행률 | 0% 8 · 1~29% 3 · 30~79% 20 · **80~99% 43** · 100% 22 | 절반 가까이가 "거의 다 됨" 에서 멈춰 있다 |
| 80~99% 에 남은 항목 105개의 내용 | 실기기 · 사용자 확인 30, 테스트 14, 커밋 8, 배포 4, 문서 2, 그 밖 47 | AI 가 스스로 끝낼 수 없는 항목과 저장소 정책이 정하는 항목이 진행률을 묶고 있다 |
| `spec.md` 에 완료 조건 체크박스를 둔 폴더 35개 | 22개는 하나도 체크 안 함, 6개는 checklist 가 100% 인데 spec 은 0개 | 같은 사실을 두 곳에서 체크하면 한쪽이 버려진다 |
| 손으로 적은 `진행 상태: N/Total` 머리말이 있는 체크리스트 37개 | 16개가 실제 체크박스 수와 다름 | 손으로 적는 숫자는 어긋난다 |
| `context.md` 87개 중 `## 변경 이력` 이 있는 것 | 13개 | "거의 얼려 두고 끝에 덧붙인다" 는 규칙은 거의 안 지켜졌다. 결정이 바뀌어도 기록이 안 남았다 |
| `TBD` · `미정` 표시가 남은 폴더 | 10개 | 누가 언제 정하는지가 없어서 그대로 남았다 |

세는 데 쓴 기준: 진행률은 `- [ ]` · `- [x]` 줄 수, 남은 항목의 분류는 항목 문구의 낱말 기준이라 "그 밖" 이 크다.

## 바깥에서 본 흐름

| 흐름 | 출처 | 이 스킬에 반영한 것 |
|---|---|---|
| 읽으면 나오는 것은 적지 않는다 | Claude Code best practices: "only write down what Claude can't find on its own". superpowers `writing-plans`: "A plan is the set of decisions the implementer cannot make alone. A plan longer than the code it describes has written the code instead." | 원칙 1. 템플릿에서 `인터페이스 / 데이터 형식` · `의존성` 절을 `정해 둔 것` 하나로 줄임 |
| 아무것도 정하지 않는 줄도 실패다 | superpowers `writing-plans`: `Lines that decide nothing ("TBD", "handle edge cases", …)` | 원칙 2. `[미정]` 에는 누가 언제 정하는지를 붙인다 |
| 끝을 확인할 방법을 먼저 준다 | Claude Code `/goal`: 좋은 조건은 "One measurable end state", "A stated check", "Constraints that matter". best practices: `Give Claude a check to run`. OpenAI ExecPlans: "Validation is not optional." | 원칙 3. `완료 조건` 을 "끝 상태 — 확인 방법" 으로, `바뀌면 안 되는 것` 절 추가 |
| AI 는 일찍 끝났다고 한다 | Anthropic, Effective harnesses for long-running agents: "Claude declares victory on the entire project too early", 기능을 "prematurely" 완료로 표시 | 원칙 4(근거와 같이 체크). `plans.py` 가 근거 없는 체크와 상태 어긋남을 짚는다 |
| 사람의 확인은 형식이 아니라 위험이 큰 곳에 쓴다 | Thoughtworks Technology Radar Vol 35: `Human-in-the-loop theater`(주의), `Risk-tiered human oversight`(시도) | 원칙 5 와 `사람이 확인할 것` 절, 상태 값 `확인 대기`. 이어받을 때마다 다시 확인받던 단계는 없앰. 보고는 사람이 봐야 할 곳만 짚는다 |
| 계획은 살아 있는 문서다 — 결정과 발견을 남긴다 | OpenAI ExecPlans: `Progress` · `Surprises & Discoveries` · `Decision Log` · `Outcomes & Retrospective` 를 반드시 둔다. superpowers `executing-plans`: "Unledgered deviation is a decision made in secret." | 원칙 6 · 7. `결정 기록`(덧붙이기만), `작업하다 알게 된 것`, `마감` 절 |
| 이어받을 때는 파일보다 실제 상태를 먼저 본다 | Anthropic, Effective harnesses: 진행 파일 → `git log` → 새 일 전에 기본 시험을 돌린다 | 절차 `이어받기` 의 2 · 3 단계, `checklist.md` 첫머리의 "이어받는 법" |
| 한 가지 절차를 모든 크기에 쓰지 않는다 | Böckeler, Understanding Spec-Driven-Development: 작은 버그에 긴 문서가 나왔고 "I'd rather review code than all these markdown files". Kiro 는 기능 · 버그 수정 · 빠른 스펙을 나눈다 | `계획 문서를 쓸지부터 정해` 절. 버그 수정은 "지금 동작 / 기대 동작 / 바뀌면 안 되는 것" |
| 지침과 문서는 쌓이면 짐이 된다 | Thoughtworks Radar Vol 35: `Agent instruction bloat` · `AI-driven documentation sprawl`(둘 다 주의). Anthropic, Harness design: 장치마다 "encodes an assumption about what the model can't do on its own" 이고 그 가정은 모델이 좋아지면 낡는다 | `준비` · `마무리` 단계와 커밋 체크박스 삭제. `SKILL.md` 를 235줄에서 줄이고 강조어를 쓰지 않음. 끝난 계획은 기록이고 지금의 사실은 코드라는 문장 |
| 꼭 지켜야 하는 것은 글이 아니라 장치로 | Claude Code best practices: `Enforce the rules that can't have exceptions` (프롬프트만으로는 보장이 안 된다) | 덮어쓰기 금지를 `plans.py new` 의 거부로, 진행률을 `plans.py` 의 계산으로, "읽기 · 보고는 자동" 을 `allowed-tools` 의 범위로 옮김 |
| 필요할 때 필요한 만큼만 읽힌다 | Thoughtworks Radar Vol 35: `Progressive context disclosure`(채택). Anthropic, Effective context engineering: 경로로 가리키고 필요할 때 읽는다 | 템플릿을 `templates/` 로 빼서 새 계획을 쓸 때만 읽힘. 이어받는 법은 `checklist.md` 첫머리에 있어 스킬이 안 읽혀도 따라갈 수 있음 |
| 끝낼 때 배운 것을 남긴다 | Compound Engineering: 일의 끝에 "capture what you learned". Thoughtworks Radar Vol 35: `Feedback flywheel`(시도) | `마감` 의 `오래 남길 것`. 다만 옮기는 것은 제안만 한다 (문서가 또 늘어나는 것을 막으려고) |

## 일부러 하지 않은 것

| 하지 않은 것 | 이유 |
|---|---|
| 작은 작업용 한 파일(`plan.md`) 형식 | 형식이 둘이면 도구와 다른 스킬(`jjw-ai-interview-decision`)이 둘 다 다뤄야 하고, 작업이 커지면 중간에 옮겨야 한다. 대신 세 파일을 짧게 쓰게 했다 |
| 요구사항 문장 형식 강제 (`WHEN … THEN …`, EARS) | Kiro · OpenSpec 이 쓰지만 여기서는 "끝 상태 — 확인 방법" 한 줄이면 확인이 된다. 형식이 늘면 문서가 길어진다 |
| 스펙을 코드의 정본으로 삼기 | Böckeler 의 분류로는 spec-anchored · spec-as-source 다. 이 스킬의 계획은 작업이 끝나면 기록으로 남는 spec-first 쪽이고, 끝난 계획을 코드에 맞춰 계속 고치는 비용을 들이지 않는다 |
| 끝난 계획을 보관 폴더로 옮기기 | OpenSpec 은 `archive/` 로 옮긴다. 여기서는 경로가 바뀌면 커밋 · 다른 문서의 링크가 끊겨서 상태 줄만 바꾼다 |
| 이미 쌓인 137개 폴더를 새 형식으로 옮기기 | 끝난 기록은 고쳐서 얻는 게 없고, 진행 중인 계획은 형식이 중간에 바뀌면 이어받는 쪽이 헷갈린다. `plans.py` 가 예전 형식도 센다 |
| 훅으로 체크 누락을 막기 | 계획이 없는 작업이 대부분이라 훅이 매번 끼어들면 방해가 더 크다. 어긋남은 `plans.py status` 가 보고한다 |
| 계획을 검토하는 별도 에이전트 단계 | Anthropic 의 Harness design 글은 만든 쪽과 평가하는 쪽을 나누라고 하지만, 이 저장소의 사용자는 서브에이전트를 직접 시킬 때만 쓴다. 스킬이 대신 정하지 않는다 |
| 컨텍스트 사용률 규칙 (40~60% 에서 끊기 등) | 2025 년 글들의 조언이다. 지금 모델과 도구에서는 필요가 줄었다 |

## 확인하지 못한 것

- 자동으로 불리는 정확도. description 을 좁게 썼지만, 엉뚱한 요청에 불리거나 불려야 할 때 안 불리는 비율은 재지 않았다. 새 세션 몇 번으로 확인할 일이다.
- "연구 → 계획 → 구현" 흐름이 더 잘게 나뉜 이름으로 바뀌었다는 이야기는 2차 요약에서만 봤다. 원문을 못 찾아서 쓰지 않았다.
- Thoughtworks Radar Vol 35 에서 개별 스펙 도구가 어느 단계에 있는지는 검색 결과로만 봤다. 위 표에는 기법 목록 페이지에서 직접 본 항목만 적었다.

## 출처

모두 2026-12-08 에 읽었다.

- Claude Code 문서: [best practices](https://code.claude.com/docs/en/best-practices.md), [goal](https://code.claude.com/docs/en/goal.md), [skills](https://code.claude.com/docs/en/skills.md), [permissions](https://code.claude.com/docs/en/permissions.md), [memory](https://code.claude.com/docs/en/memory.md)
- Anthropic: [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), [Harness design for long-running application development](https://www.anthropic.com/engineering/harness-design-long-running-apps), [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- OpenAI: [Using PLANS.md for multi-hour problem solving (ExecPlans)](https://developers.openai.com/cookbook/articles/codex_exec_plans.md) — 보관 처리된 글, [Run long horizon tasks with Codex](https://developers.openai.com/cookbook/examples/codex/long_horizon_tasks)
- obra/superpowers: [writing-plans](https://github.com/obra/superpowers/blob/main/skills/writing-plans/SKILL.md), [executing-plans](https://github.com/obra/superpowers/blob/main/skills/executing-plans/SKILL.md)
- Thoughtworks Technology Radar Vol 35 (2026-11): [Techniques](https://www.thoughtworks.com/radar/techniques)
- Birgitta Böckeler: [Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html)
- 스펙 도구: [Kiro specs](https://kiro.dev/docs/specs/), [OpenSpec](https://github.com/Fission-AI/OpenSpec), [Spec Kit](https://github.com/github/spec-kit)
- 그 밖: [HumanLayer, Advanced Context Engineering for Coding Agents](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/ace-fca.md), [Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin)
