# jjw-ai-skills

Claude Code 와 Codex 에서 쓰는, 직접 만든 스킬 모음입니다.
스킬은 `/스킬이름` 으로 부르는 작은 작업 절차예요. 자주 반복하는 일을 한 번 정리해 두고 매번 같은 방식으로 시키기 위해 만들었습니다.

## 3분 만에 시작하기

```bash
git clone https://github.com/JeongJaew0n/jjw-ai-skills.git
cd jjw-ai-skills
./bin/install.sh
```

이게 전부입니다. 이제 **새 세션을 열고** `/` 를 치면 아래 스킬들이 목록에 나옵니다.

> 이미 켜 둔 세션에는 안 보여요. 스킬은 세션이 시작될 때 읽히기 때문에, 설치한 뒤 한 번은 새로 열어야 합니다.

상태줄(hud)까지 쓰고 싶으면 새 세션에서 한 번만 더 입력합니다.

```
/hud:setup
```

## 스킬 부르는 법

- **`/스킬이름`** 또는 **`$스킬이름`** 으로 부릅니다. 예: `/diagnose 저장 버튼 누르면 500 에러`
- 대부분은 **슬래시로 불러야만** 움직이는 수동 스킬이에요. 이름만 말하면("diagnose 로 봐줘") AI 가 알아서 실행하지 않고, 슬래시로 불러 달라고 안내해요. 무거운 절차가 엉뚱한 때 시작되지 않게 하려는 거예요.
- 몇 개는 **필요하면 AI 가 알아서 쓰는** 자동 스킬이에요. 지금은 `cmux-where`, `tailnet-home`, `android-device-test`, `jjw-app-init`, `jjw-glossary`, `ai-plan-docs`, `jjw-only-human`, `jjw-autobuild` 여덟 개입니다.
  - "왼쪽 터미널에 물어봐" 라고 하면 `cmux-where` 로 위치부터 알아내요.
  - "테일넷 스킬 참조해" 라고 하면 `tailnet-home` 을 써요.
  - "폰에서 확인해" 라고 하면 `android-device-test` 의 절차와 함정 목록을 따라요.
  - "새 프로젝트 만들자" 라고 하면 `jjw-app-init` 이 초기 세팅을 할지와 git·커밋·브랜치 규칙을 먼저 물어요.
  - 한국어 문서를 쓰거나 다듬을 때는 `jjw-glossary` 사전대로 표현을 골라요.
  - "남은 계획 뭐 있어" 라고 하면 `ai-plan-docs` 가 `docs/plans/` 의 계획이 어디까지 됐는지 세어 줘요. 계획을 쓰거나 이어갈 때도 그 스킬의 템플릿과 절차를 따라요.
  - 로그인·OAuth 동의·잠금 해제·권한 창·공개 배포처럼 사람이 해야 하는 일을 만나면 `jjw-only-human` 목록을 보고, 우회하지 않고 무엇을 어디서 하면 되는지 정리해서 넘겨요.
  - "이 앱 만들어 줘" 처럼 새 앱·제품을 통째로 맡기거나 "autobuild 로 해" 라고 하면 `jjw-autobuild` 로 조사부터 구현·검증까지 해요. 버그 수정·작은 변경·리뷰에는 쓰지 않아요.
  - 알아서 하는 건 조회·확인까지예요. 무언가를 바꾸는 일(다른 터미널에 입력하기, 앱 올리기, 기기에 탭 보내기, 프로젝트 파일 만들기, 있는 문서 고치기, 계획 폴더를 새로 만들거나 마감하기)은 직접 요청했거나 확인했을 때만 해요. 다만 프로젝트 규칙이 "계획을 먼저 쓴다" 고 정해 둔 저장소에서는 여러 단계짜리 작업을 시작할 때 계획 폴더를 만들어요.
- 어떤 스킬을 자동으로 둘지 정하는 기준은 [AGENTS.md](AGENTS.md) 에 있어요.

## 어떤 스킬이 있나

<!-- 스킬을 추가·수정하면 아래 표도 함께 고칩니다. 맞는 묶음에 한 줄 넣으면 됩니다. -->

### 개발 흐름 — 계획하고, 만들고, 리뷰하고, 고치기

| 스킬 | 언제 쓰나 |
|---|---|
| [jjw-app-init](skills/jjw-app-init/) | 새 프로젝트를 시작할 때. git 규칙·`docs/` 골격·README·CLAUDE.md 같은 첫 세팅을 물어보며 한 번에 끝냅니다. 새 프로젝트를 만들면 부르지 않아도 먼저 물어봐요 |
| [jjw-ai-interview-decision](skills/jjw-ai-interview-decision/) | 기능을 만들기 **전에**. 코드를 읽고 맥락별 설계를 쓴 뒤, 숨은 결정을 `Q-A1` · `P1` 처럼 번호 붙은 질문으로 뽑아 하나씩 함께 정하고 `docs/plans/` 에 남깁니다 |
| [jjw-autobuild](skills/jjw-autobuild/) | 한 문장짜리 아이디어·문제만 주고 끝까지 맡길 때. 직접 웹에서 조사하고, 범위와 UX를 정하고, 구현하고, 실제로 써 보며 검증한 뒤 근거와 함께 보고해요. 따로 떨어진 서브에이전트에서 돌아요. 새 앱을 통째로 맡기거나 "autobuild 로 해" 라고 말로 불러도 돼요 |
| [ai-plan-docs](skills/ai-plan-docs/) | 여러 단계짜리 작업의 계획을 `docs/plans/` 에 남기고, 이어받고, 마감할 때. 끝났는지를 무엇으로 확인하는지까지 적어 두고, 열린 계획이 어디까지 됐는지는 스크립트가 세어 줘요. 말로 불러도 돼요 |
| [review-code-intent](skills/review-code-intent/) | PR 을 리뷰할 때. "왜 만들었나 / 안전한가 / 의도대로 됐나" 세 갈래로 나눠 `docs/reviews/` 에 문서로 남깁니다 |
| [diagnose](skills/diagnose/) | 버그를 잡을 때. 원인을 찾기 전에는 고치지 않고, 찾은 원인은 기록으로 남겨 다음에 다시 겪지 않게 합니다 |

### Claude Code 자체를 다루기

| 스킬 | 언제 쓰나 |
|---|---|
| [hud](skills/hud/) | 상태줄에 레포·브랜치·현재 폴더·모델·컨텍스트 사용률·비용을 보여줍니다. 설치 후 `/hud:setup` 한 번 |
| [what-did-i-do-today](skills/what-did-i-do-today/) | "오늘 내가 뭘 시켰지?" 모든 세션의 입력을 모아 세션별로 보여줍니다. 기간을 바꿀 수도 있어요 |
| [ai-skill-integration](skills/ai-skill-integration/) | Claude 와 Codex 에 설치된 스킬이 서로 달라졌을 때. 어느 쪽이 최신인지 근거를 보여주고, 고른 방향으로 맞춥니다 |
| [claude-sessions](skills/claude-sessions/) | "지금 다른 Claude 세션 돌고 있나?" 이 맥의 세션을 모두 찾아 폴더·작업 중/대기·마지막 활동을 표로 보여줍니다. 읽기만 해요 |
| [ai-mistake-log](skills/ai-mistake-log/) | AI 가 사고를 쳤을 때. 경위를 기록하고, 다시 안 하도록 규칙을 모든 세션이 읽는 전역 지침에 넣어요. 명령 모양으로 막을 수 있는 실수는 실행 전에 거부하는 훅까지 걸어요. 기록은 저장소 밖(`~/.claude/mistakes/`)에 둬요 |
| [jjw-only-human](skills/jjw-only-human/) | AI 가 대신하면 안 되거나 못 하는 일의 목록. 로그인·동의·비밀번호·잠금 해제·권한 창·결제·공개 배포·눈 확인 같은 일을 만나면, 왜 사람 몫인지(법·약관·OS 설계 근거)와 무엇을 어디서 하면 되는지 정리해서 넘겨요. 사람 몫처럼 보이지만 AI 가 해도 되는 일도 적어 둬요. 말로 불러도 돼요 |
| [create-another-rc-session](skills/create-another-rc-session/) | 폰(Remote Control)에서 다른 폴더로 옮길 수 없을 때. 그 폴더에서 새 세션을 띄워 줍니다 |

### 글쓰기

| 스킬 | 언제 쓰나 |
|---|---|
| [jjw-glossary](skills/jjw-glossary/) | AI 가 쓴 문서에 어색한 용어·외래어·약어가 섞였을 때. 내가 한 번 고친 표현을 사전으로 모아 두고 그대로 바꾸게 해요. 파일을 주면 걸리는 곳을 고친 문장과 함께 보여줘요. 말로 불러도 돼요 |

### 터미널(cmux)

| 스킬 | 언제 쓰나 |
|---|---|
| [cmux-where](skills/cmux-where/) | "왼쪽 터미널", "아래 창" 이 실제로 어디인지 화면 좌표로 알아냅니다. 말로 불러도 돼요 |
| [cmux-appearance](skills/cmux-appearance/) | 지금 쓰는 색감·글꼴 설정을 기록해 둔 곳. 설정이 날아갔거나 다른 컴퓨터에서 같은 화면을 만들 때 되돌립니다 |

### 폰에서 열기 (Tailscale·홈 서버)

| 스킬 | 언제 쓰나 |
|---|---|
| [tailnet-home](skills/tailnet-home/) | 만든 웹앱을 폰에서 열고 싶을 때. 정적 폴더든 이 맥에서 도는 로컬 서버든 홈 서버에 올리고 폰 쪽 주소로 실제로 열리는지까지 확인합니다. Tailscale 상태도 한 번에 보여줘요. 올린 앱을 폰 화면(390px, 밝게·어둡게)으로 열어 보는 `bin/phone-check.mjs` 와 홈 앱 기준(`references/app-checklist.md`)도 있어요. 말로 불러도 돼요 |

### Android 실기기

| 스킬 | 언제 쓰나 |
|---|---|
| [android-device-test](skills/android-device-test/) | adb 로 연결한 폰에서 앱을 확인할 때. 탭하기 전에 앱이 맨 앞인지 보고, 테스트하는 동안 폰·맥 소리를 0 으로 두고, 테스트로 바뀐 설정을 원래대로 돌리고, 스크린샷 픽셀로 판정해요. 겪어 본 Android 함정 목록도 들어 있어요. 말로 불러도 돼요 |

### 게임 만들기

| 스킬 | 언제 쓰나 |
|---|---|
| [game-master](skills/game-master/) | 나중에 게임에 쓰고 싶은 걸 만났을 때. 마음에 든 음악·그림·조작감·참고작을 출처, 정확한 위치, 내가 한 말, 게임에 그대로 넣어도 되는지와 함께 적어 둬요. 게임을 만들 때 다시 꺼내 봅니다. 자료는 이 저장소 밖(`~/.claude/game-master/`, 게임마스터 프로젝트의 `materials/` 로 가는 링크)에 두고, 넣은 뒤 그 프로젝트의 자료 화면에도 보이게 해요 |

### 플러그인·확장 프로그램 만들기

| 스킬 | 언제 쓰나 |
|---|---|
| [obsidian-plugin-local-deployment](skills/obsidian-plugin-local-deployment/) | 만든 Obsidian 플러그인을 내 vault 에 바로 배포합니다. vault 위치는 처음 한 번만 물어봅니다 |
| [obsidian-plugin-troubleshooting](skills/obsidian-plugin-troubleshooting/) | Obsidian 플러그인 만들다 겪은 문제들의 색인. 앱이 멈추거나 클립보드 서식이 깨지면 먼저 여기서 찾아봅니다 |
| [vscode-vsix-local-deployment](skills/vscode-vsix-local-deployment/) | 로컬에서 만든 VS Code 확장(VSIX)을 설치하고, 제대로 들어갔는지 ID 와 버전으로 확인합니다 |
| [chrome-extension-ai-guidance](skills/chrome-extension-ai-guidance/) | Chrome 팀의 "AI 로 확장 만들기" 가이드를 매번 새로 읽어와 내 프로젝트에 적용할지 판단합니다. 판단만 하고 설치는 하지 않아요 |

## 설치가 잘 됐는지 보기

```bash
./bin/install.sh --check      # 지금 상태만 보여줍니다. 아무것도 바꾸지 않아요
./bin/install.sh --dry-run    # 설치하면 무슨 일이 일어날지 미리 보기
```

스킬마다 `.claude` 와 `.codex` 두 줄이 나옵니다. `이미 연결됨` 이면 끝난 것이고, `연결 예정` 이면 `./bin/install.sh` 를 한 번 더 돌리면 됩니다.

## 알아두면 좋은 것

**복사가 아니라 링크로 설치됩니다.** `~/.claude/skills/` 와 `~/.codex/skills/` 에 이 저장소를 가리키는 심볼릭 링크가 걸려요. 그래서 여기서 `git pull` 만 하면 설치된 스킬도 같이 새 버전이 됩니다. (예전에 복사본으로 설치했다가 어느 쪽이 최신인지 알 수 없게 된 적이 있어서 이렇게 바꿨습니다.)

**`agents/openai.yaml` 은 손대지 않아도 됩니다.** 각 스킬 폴더에 있는 이 파일은 Codex 용인데, `install.sh` 가 `SKILL.md` 를 보고 자동으로 만들어요. 고쳐도 다음 설치 때 덮어씌워집니다.

**저장소에 없는 스킬은 건드리지 않습니다.** 전역에 따로 넣어 둔 스킬이 있어도 `install.sh` 는 목록에만 보여주고 지우지 않아요.

## 더 알아보기

- 스킬을 새로 만들거나 고치려면 → [AGENTS.md](AGENTS.md) (작성 규칙과 "왜 슬래시로만 부르게 했나")
- 이 저장소에서 작업하는 규칙(커밋·브랜치·문서 위치) → [CLAUDE.md](CLAUDE.md)
- 각 스킬이 정확히 무엇을 하는지 → 해당 폴더의 `SKILL.md`
