# 근거 — 왜 어떤 일은 사람만 해야 하나

catalog.md 의 항목과 SKILL.md 의 판정 기준이 기대는 근거야. 항목의 `근거:` 줄이 아래 `F-NN` 을 가리켜.

- **조사일: 2026-12-12.** 웹에서 원문을 찾아 확인했어. 확인 수준을 근거마다 적었어.
  - `원문` — 공식 문서·법 조문·논문 본문에서 직접 확인
  - `요약만` — 검색 결과 요약이나 2차 자료로만 확인. 판정을 이것 하나에 기대지 마.
- 법·약관·제품 정책은 바뀌어. 항목을 다시 볼 때 여기 주소부터 다시 열어 봐. 내용이 바뀌었으면 이 파일을 먼저 고치고, 그다음 항목을 고쳐.
- 법률 자문이 아니야. 이 스킬이 "사람에게 넘길지" 를 정하는 데 쓰는 근거야.

## 1. 책임 — AI 는 법적 주체가 아니다

| ID | 내용 | 출처 | 확인 |
|---|---|---|---|
| F-01 | 미국 UETA §14·E-SIGN: 전자 대리인(electronic agent)의 행위로도 계약이 성립하지만, 그 행위가 **묶이는 사람에게 귀속**될 때만이다. 언제 귀속되는지는 대리법이 메운다(2025–2026 해설). AI 가 한 계약·가입·동의는 법적으로 사용자의 행위가 된다 | https://www.revisor.mn.gov/statutes/cite/325L.14/pdf · https://law.stanford.edu/wp-content/uploads/2025/11/AutonomousAgentsandUETA.pdf · https://proskauer.com/blog/contract-law-in-the-age-of-agentic-ai-whos-really-clicking-accept | 원문(조문), 해설 |
| F-02 | Amazon v. Perplexity (미 연방 제9항소법원, 2026-08-04): 쇼핑 에이전트로 접속한 주체를 개발사가 아니라 **사용자**로 봤다. 에이전트의 행위 책임이 사람 쪽에 남는다는 방향 | https://news.bloomberglaw.com/ip-law/perplexity-overturns-amazon-ban-on-ai-shopping-bot-on-appeal | 요약만 (판결문 미확인, 재심리 여부 미정) |
| F-03 | OpenAI "Practices for Governing Agentic AI Systems" §4.2: 되돌릴 수 없는 큰 금융 거래처럼 **사용자가 위임하기에 너무 중요한 결정**이 있다. 빠르게 많이 승인하면 하나하나를 따져 볼 능력이 줄어든다 | https://cdn.openai.com/papers/practices-for-governing-agentic-ai-systems.pdf (2023-12) | 원문 |
| F-04 | Elish, "Moral Crumple Zones" (2019): 사람이 실제로는 통제하지 못했어도 결과의 책임은 가장 가까운 사람에게 떨어진다. AI 가 만든 결과에 사람이 버튼만 누르게 하면 그 사람이 책임을 떠안는다 | https://doaj.org/article/97ff6743ea7a44a5ade2a04fd2c57a3c | 원문(초록) |

## 2. 본인 — 본인임을 증명하는 장치는 본인이 써야 뜻이 있다

| ID | 내용 | 출처 | 확인 |
|---|---|---|---|
| F-05 | 전자서명법 제2조: 전자서명은 **서명자의 신원**과 서명자가 서명했다는 사실을 확인하려는 것이다. 대신 서명하면 정의 자체가 깨진다 | https://www.lawtimes.co.kr/opinion/194723 | 요약만 (2차 자료의 조문 인용) |
| F-06 | 전자금융거래법 제6조 ③·제49조 ④: 접근매체(인증서·OTP·비밀번호 등)를 양도·대여·보관·전달하면 안 되고 처벌된다(5년 이하 징역 또는 3천만 원 이하 벌금). 접근매체 사용을 위임하면 이용자의 중대한 과실로 손실이 이용자에게 갈 수 있고, AI 에이전트가 이용자 자격 증명을 쓰는 것도 여기에 들 수 있다는 분석이 있다 | https://korea.legal/wiki/%ec%a0%91%ea%b7%bc%eb%a7%a4%ec%b2%b4-%ec%a0%9c%ec%a7%80%ed%96%89%ec%9c%84/ · https://www.lawtimes.co.kr/news/articleView.html?idxno=229080 | 요약만 (조문 원문 미확인) |
| F-07 | 미국 Regulation E 해설: 자격 증명을 사람이든 AI 든 제3자에게 넘기면 그 뒤의 이체는 승인된 것으로 추정돼, 사용자가 분쟁 보호를 잃는다 | https://www.goodwinlaw.com/en/insights/publications/2026/06/insights-technology-aiml-authorizing-agentic-payments | 원문(해설) |
| F-08 | WebAuthn Level 3 (W3C 권고, 2026-08-25): 패스키의 "사용자 확인" 은 기기에서 하는 PIN·생체 확인이고, "사용자 존재 확인" 은 보통 손을 대는 것이다. 사람의 몸이나 기기 안의 비밀이 있어야 한다 | https://www.w3.org/TR/webauthn-3/ | 원문 |
| F-09 | Google 계정 도움말: 소프트웨어 자동화로 조종되는 브라우저나 다른 앱 안에 박힌 브라우저에서는 로그인을 막을 수 있다 | https://support.google.com/accounts/answer/7675428 | 원문 (날짜 표기 없음) |
| F-10 | 개발자 본인 인증: Google Play 는 본인 인증 전에는 게시할 수 없고, Android 개발자 인증은 2026-09-30 일부 국가부터, 2027 년 전 세계로 확대된다. Apple 개발자 등록도 본인 인증이 필요하다 | https://support.google.com/googleplay/android-developer/answer/14177239 · https://android-developers.googleblog.com/2026/03/android-developer-verification-rolling-out-to-all-developers.html · https://developer.apple.com/support/identity-verification | 원문 |

## 3. 동의·가치 — 동의와 취향·가치 판단은 그 사람의 것이다

| ID | 내용 | 출처 | 확인 |
|---|---|---|---|
| F-11 | GDPR 제4조 11호: 동의는 정보주체가 **자기 의사를 표시하는 것**으로 정의된다. 제22조: 법적 효과가 있는 결정이 오로지 자동 처리로 내려지지 않을 권리, 사람의 개입을 요구할 권리 | https://gdpr-info.eu/art-4-gdpr/ · https://gdpr-info.eu/art-22-gdpr/ | 원문 (제22조 개정 논의 진행 중) |
| F-12 | Google OAuth 2.0 정책: 박힌 브라우저(embedded user-agent)로 승인 요청을 보내면 안 되고, 사용자가 Google 승인 서버와의 연결을 직접 확인할 수 있어야 한다(`disallowed_useragent`) | https://developers.google.com/identity/protocols/oauth2/policies (2026-08-05 갱신) | 원문 |
| F-13 | YouTube API 개발자 정책: 사용자가 자기 대신 하는 행동을 알고 **적극적으로 동의**해야 하고 최종 권한을 가진다. 사전의 구체적이고 명시적인 동의 없이 조회·업로드·댓글·좋아요를 자동으로 하면 안 된다 | https://developers.google.com/youtube/terms/developer-policies | 원문 |
| F-14 | Claude 헌법(2026-01-20): 되돌릴 수 없는 상황의 나쁨에 무게를 두고("애매하면 하지 마"), 사용자 자신의 삶과 권한 안의 일에 대한 결정권을 존중한다 | https://raw.githubusercontent.com/anthropics/claude-constitution/main/20260120-constitution.md | 원문 |
| F-15 | Anthropic 컴퓨터 사용 문서: 쿠키 수락, 금융 거래, 약관 동의처럼 **적극적 동의**가 필요한 일은 사람에게 확인받으라 | https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool | 원문 |
| F-16 | Claude in Chrome: 권한과 상관없이 구매·계정 만들기·민감한 카드·신분 정보 다루기는 막혀 있고, 권한 부여·민감 정보 입력·영구 삭제는 늘 명시 승인이 필요하다. CAPTCHA 우회는 금지 | https://support.claude.com/en/articles/12902446-claude-in-chrome-permissions-guide · https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely | 원문 (페이지에 상대 날짜만) |
| F-17 | GitHub 이용약관: 계정은 사람이 만들어야 하고 봇·자동 방식으로 만든 계정은 허용되지 않는다. 기계 계정은 사람이 만들고 그 사람이 책임진다 | https://docs.github.com/en/site-policy/github-terms/github-terms-of-service (2026-04-27 시행) | 원문 |

## 4. 되돌림 — 되돌릴 수 없거나 멀리 퍼지는 일

| ID | 내용 | 출처 | 확인 |
|---|---|---|---|
| F-18 | Anthropic "안전하고 믿을 수 있는 에이전트 틀" (2025-08-04): 특히 중대한 결정 전에는 목표를 어떻게 이룰지에 대한 통제권을 사람이 가져야 한다 | https://www.anthropic.com/news/our-framework-for-developing-safe-and-trustworthy-agents | 원문 |
| F-19 | OWASP LLM06:2025 과도한 행위 능력: 영향이 큰 행동은 사람이 승인하게 하라 | https://genai.owasp.org/llmrisk/llm062025-excessive-agency/ | 원문 |
| F-20 | Krakovna 외 (2018) 상대 도달 가능성: 도달할 수 있던 상태를 끊어 버리는 행동에 벌점을 준다. 되돌릴 수 없는 행동을 더 무겁게 보는 형식적 근거 | https://arxiv.org/abs/1806.01186 | 원문(초록) |
| F-21 | Salerno 외 (2026-10-05): 실무자들은 되돌리기 쉬운지와 영향이 얼마나 퍼지는지로 승인 여부를 정한다. 반복된 승인을 고정된 선호로 보지 말고, 한 행동을 거절한 것과 접근 전체를 거절한 것을 구분해야 한다 | https://arxiv.org/abs/2610.06047 | 원문(초록) |

## 5. 현장 — 몸이 있어야 하거나, 그 사람이 직접 겪어야 판정되는 일

| ID | 내용 | 출처 | 확인 |
|---|---|---|---|
| F-22 | Android adb 문서: 처음 연결하면 폰에 이 컴퓨터의 RSA 키를 받을지 묻는 창이 뜨고, 이 장치는 **기기 잠금을 풀고 그 창에 답할 수 있어야만** adb 명령이 되게 한다. 무선 디버깅은 폰에 뜬 QR·페어링 코드가 필요하다 | https://developer.android.com/tools/adb | 원문 |
| F-23 | 같은 문서: 신뢰된 adb 는 `pm grant`(앱 매니페스트에 선언된 권한) 와 `install -g` 로 런타임 권한을 줄 수 있다. **Android 런타임 권한 창은 사람만의 일이 아니다** | https://developer.android.com/tools/adb | 원문 |
| F-24 | macOS 개인정보 보호 설정은 기기 관리(MDM)로 켤 수 없고 끌 수만 있는 것이 있다(화면 기록·카메라·마이크). 손쉬운 사용·전체 디스크 접근은 관리되는 Mac 에서만 미리 허용할 수 있다. 개인 Mac 에서는 사용자가 시스템 설정에서 허용한다. iOS 권한은 시스템 알림에서 사용자가 고른다 | https://support.apple.com/guide/deployment/dep38df53c2a/web · https://support.apple.com/guide/platform-support/supae21a43c8 · https://developer.apple.com/documentation/uikit/requesting-access-to-protected-resources | 원문 (일부 요약만) |

## 6. 사람 확인이 뜻을 가지려면

| ID | 내용 | 출처 | 확인 |
|---|---|---|---|
| F-25 | EU AI Act 제14조 ④: 감독하는 사람은 시스템의 한계를 이해하고, 자동화 편향을 알고, 결과를 해석하고, 쓰지 않기로 하거나 멈출 수 있어야 한다. 제26조: 그 사람은 필요한 역량·교육·**권한**이 있어야 한다. 고위험 의무 적용은 디지털 옴니버스(규정 2026/1744)로 2027-12-02(부속서 III)로 미뤄졌다 | https://artificialintelligenceact.eu/article/14/ · https://artificialintelligenceact.eu/article/26/ · https://www.europarl.europa.eu/legislative-train/package-digital-package/file-digital-omnibus-on-ai | 원문 |
| F-26 | 인공지능 기본법(2026-01-22 시행) 제34조: 고영향 AI 사업자에게 사람의 관리·감독 의무 | https://www.lawtimes.co.kr/news/articleView.html?idxno=229706 | 요약만 (조문 원문 미확인, 2026 개정 진행 중) |
| F-27 | Anthropic Claude Code auto mode: 사용자는 권한 창의 93%(2026-03 글)·97%(2026-08 글)를 승인한다. 1,053 명 시험에서 사람의 검토는 위험한 명령의 13.6% 만 잡았다. **사람이 "예" 를 누르는 것만으로는 확인이 되지 않는다** | https://www.anthropic.com/engineering/claude-code-auto-mode · https://claude.com/blog/auto-mode-default-in-claude-code | 원문 (두 글의 숫자가 다름) |
| F-28 | 자동화 편향: 전문가에게도 생기고 연습으로 없어지지 않는다(Parasuraman·Manzey 2010). 사람의 감독을 요구하는 정책 41 개를 보면, 사람이 그 감독을 실제로 못 하는 경우가 많고 오히려 결함 있는 시스템에 정당성을 준다(Green 2022) | https://journals.sagepub.com/doi/10.1177/0018720810376055 · https://arxiv.org/abs/2109.05067 | 원문(초록) |
| F-29 | OWASP 에이전트 Top 10 ASI09 (2025-12-09): 확신에 찬 매끄러운 설명이 사람을 속여 해로운 행동을 승인하게 했다. **넘기는 말 자체가 사람을 몰 수 있다** | https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/ | 원문 |
| F-30 | 결제망의 에이전트 규칙: Visa Intelligent Commerce 는 금액이 크거나 이상한 구매에 패스키(생체)로 소비자 확인을 받고, Mastercard Agent Pay 의 첫 실거래도 카드 소지자 동의로 인증됐다. 사람의 승인을 **나중에 증명할 수 있는 형태로** 남긴다 | https://developer.visa.com/capabilities/visa-intelligent-commerce · https://newsroom.mastercard.com/news/europe/en/perspectives/en/2026/europe-is-building-the-foundations-for-trusted-agentic-commerce/ | 원문 |

## 7. 목록이 낡는 속도 — "AI 가 못 한다" 는 몇 달 만에 틀린다

| ID | 내용 | 출처 | 확인 |
|---|---|---|---|
| F-31 | METR (2026-11-20): 최신 모델이 50% 성공하는 작업 길이가 약 **3.6 개월마다 두 배**가 된다(95% 신뢰구간 2.1–4.9 개월) | https://metr.org/blog/2026-11-20-q4-2026-capability-update/ | 원문 일부 + 2차 보도 |
| F-32 | OSWorld-Verified 의 사람 기준은 약 72% 인데, 2025-12 에 에이전트가 72.6% 를 넘었고 2026 년 중반 보고치는 85–90% 다(대부분 회사 자체 발표) | https://xlang.ai/blog/osworld-verified | 원문 + 회사 발표 |
| F-33 | 2025 년에 이미 에이전트가 Cloudflare 의 "로봇이 아닙니다" 확인을 눌러 통과했고, 그림 CAPTCHA 도 풀렸다. **할 수 있게 된 것과 해도 되는 것은 다르다** — Cloudflare 가 인정하는 길은 우회가 아니라 서명된 에이전트로 자기를 밝히는 것이다 | https://www.malwarebytes.com/blog/news/2025/09/chatgpt-solves-captchas-if-you-tell-it-theyre-fake · https://developers.cloudflare.com/bots/concepts/bot/signed-agents | 원문 |
| F-34 | Claude Code 권한 규칙은 모델이 아니라 Claude Code 가 집행한다. deny → ask → allow 순서로 적용된다 | https://code.claude.com/docs/en/permissions | 원문 |

## 이 근거에서 나온 판단

- **AI 전용 법(EU AI Act·인공지능 기본법)은 주로 고위험 AI 를 만드는·쓰는 회사의 의무다.** 개인 개발 에이전트에게 "사람이 해야 한다" 를 실제로 거는 건 더 오래된 법이다: 귀속(F-01), 본인 확인(F-05·F-08), 동의(F-11), 넘길 수 없는 자격 증명(F-06·F-07). 그래서 목록의 뿌리를 AI 규제가 아니라 이 넷에 뒀어.
- **"못 한다" 와 "하면 안 된다" 를 섞지 않는다.** 능력은 3–4 개월마다 바뀌지만(F-31~F-33) 책임·본인·동의는 모델이 좋아져도 그대로다. 능력 때문에 사람에게 넘긴 항목만 기한을 둔다.
- **사람의 "예" 는 그 자체로 안전장치가 아니다**(F-27·F-28). 넘길 때는 사람이 아니라고 말할 수 있을 만큼의 정보와, 하지 않는 선택지를 같이 줘야 한다(F-25·F-29). 사람 몫이 아닌 일까지 넘기면 승인 피로만 늘어난다 — 그래서 "사람 몫 아님" 항목도 목록에 둔다(F-23).
