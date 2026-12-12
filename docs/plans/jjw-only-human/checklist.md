# checklist — jjw-only-human

> **상태: 완료** · 시작 2026-12-12
>
> 이어받는 법 — ① 아래 "지금 상태" 를 읽는다. ② `git log` · `git status` 와 대조해 이 파일과 어긋난 곳을 먼저 고친다. ③ "다음 할 일" 부터 한다.
> 항목을 끝내면 바로 체크하고 근거(돌린 명령과 결과, 커밋)를 그 줄에 남긴다. 확인하지 않은 것은 체크하지 않는다.
> 계획과 다르게 가야 하면 spec.md 를 먼저 고치고, 이유를 context.md 의 결정 기록에 덧붙인다.
> 상태 값: 초안 → 진행 중 → 확인 대기 → 완료 (또는 중단)

## 지금 상태

- 다음 할 일: 없음. 다음 점검은 `catalog.py stale` 이 항목을 보여 줄 때(가장 이른 것 2027-12-12)
- 막힌 것: 없음
- 마지막 확인: 2026-12-12 `./bin/test-all.sh` 19/19 통과

## 할 일

### 1. 근본 조사 — 끝나면: 근거마다 출처와 확인 수준이 있음
- [x] 법·규제, 플랫폼 정책·OS 설계, AI 안전·사람 판단 연구·능력 변화, 사용자 실제 사례 — 네 갈래로 나눠 조사. 핵심 출처 세 개(METR, Anthropic auto mode, adb 문서)는 직접 다시 검색해 확인
- [x] `references/foundations.md` 에 F-01~F-34 를 정리하고, 요약만 본 것은 따로 표시

### 2. 스킬 — 끝나면: `catalog.py check` 문제 없음
- [x] SKILL.md 작성: 판정 기준, 넘기는 법, 아는 것에 갇히지 않기, 목록 쓰는 법, 항목 넣기
- [x] `references/catalog.md` 작성: OH-01~OH-15, 사람 몫 아님 OH-90·OH-91
- [x] `bin/catalog.py` (list·find·show·check·stale) 와 `catalog.test.py` (24개)

### 3. 저장소 반영 — 끝나면: 설치 확인
- [x] README 의 자동 스킬 안내와 표, AGENTS.md 의 자동 스킬 표와 이유
- [x] `./bin/install.sh` 로 `~/.claude/skills`·`~/.codex/skills` 에 링크하고, Codex 정책 `allow_implicit_invocation: true` 확인

## 검증 — spec.md 완료 조건

- [x] D1 — 근거: install.sh 출력 `jjw-only-human policy: allow_implicit_invocation=true`, `.claude`·`.codex` 연결. frontmatter `disable-model-invocation: false`. description 562자
- [x] D2 — 근거: foundations.md 의 근거 34개에 출처와 확인 수준이 있음. SKILL.md 판정 표의 근본마다 F 번호가 있음
- [x] D3 — 근거: `catalog.py check` → "항목 17개 — 문제 없음". `stale --today 2027-04-01` → 다시 볼 항목 없음(아직 못 함 항목이 없음). 시험 `test_capability_entry_expires_after_90_days` 통과
- [x] D4 — 근거: `RealCatalogTest.test_requested_cases_are_findable` 가 OAuth 동의·로그인·잠금·앱 지우기·권한·공개 배포·비밀번호·눈을 모두 찾음
- [x] D5 — 근거: `./bin/test-all.sh` → "시험 파일 19개 중 통과 19, 실패 0"
- [x] D6 — 근거: 새 파일과 바뀐 파일에 계정·호스트·기기·이메일 패턴 grep → 결과 없음
- [x] D7 — 근거: 커밋·푸시 뒤 `git status -sb` 와 링크(`ls -la ~/.claude/skills/jjw-only-human ~/.codex/skills/jjw-only-human`)

## 사람이 확인할 것

- [ ] 판정 기준과 초기 목록이 사용자가 생각한 "사람만 하는 일" 과 맞는지 — `skills/jjw-only-human/references/catalog.md` 를 읽고 빠진 일이나 틀린 판정을 말해 주면 됨. 특히 OH-90(Android 런타임 권한은 사람 몫 아님)은 사용자가 처음에 꼽은 틀과 다르게 판정했음

## 미룬 것

- 훅으로 기계적 차단: 사람 몫인 일은 명령 문자열로 가리기 어렵다. 막을 수 있는 모양이 생기면 `ai-mistake-log` 의 bash-guard 에 넣는다.
- 전역 `~/.claude/CLAUDE.md` 에 한 줄 넣기: 요청에 없었다. 자동 스킬 description 으로 충분한지 먼저 본다.

## 마감

- 결과: 자동 스킬 `jjw-only-human`. 근거 34개, 항목 17개, 시험 24개
- 목표와 달라진 점: 사용자가 꼽은 "권한 승인 창" 을 나눴다. Android 런타임 권한은 사람 몫 아님, macOS·iOS 권한과 디버깅 첫 승인은 사람 몫
- 남은 일: 사용자 확인(위)
- 오래 남길 것: "못 한다" 와 "하면 안 된다" 를 섞지 않는다. 능력 항목만 90일 기한
