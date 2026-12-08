#!/usr/bin/env python3
"""plans.py 시험. 임시 디렉터리 안에서만 폴더를 만들고 git init 한다. git global 설정은 임시 파일
(GIT_CONFIG_GLOBAL)로 바꿔 두므로 실제 저장소·설정은 건드리지 않는다.

  python3 -I plans.test.py        exit 0 전부 기대대로, 1 아니면
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest

sys.dont_write_bytecode = True   # 저장소 안에 __pycache__ 를 만들지 않는다
HERE = os.path.dirname(os.path.realpath(__file__))
TOOL = os.path.join(HERE, 'plans.py')
GIT = shutil.which('git')

spec = importlib.util.spec_from_file_location('plans', TOOL)
PLANS = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PLANS)

HEADER = """# checklist — {slug}

> **상태: {status}** · 시작 2026-12-01
>
> 이어받는 법 — ① 아래 "지금 상태" 를 읽는다.
> 상태 값: 초안 → 진행 중 → 확인 대기 → 완료 (또는 중단)

## 지금 상태

- 다음 할 일: 2단계
- 막힌 것: 없음
"""

SPEC = """# spec — {slug}

## 목표

무엇인가를 만든다.

## 완료 조건

- D1. 시험이 통과한다 — 확인: `make test` → 실패 0
- D2. 폰에서 알람이 울린다 — 확인: (사람) 알람을 맞추면 → 소리가 난다
{more}
## 정해 둔 것

없음
"""


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def snapshot(root):
    """root 아래 모든 파일의 (상대경로 → 바이트). .git 은 빼고 본다."""
    out = {}
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '.git']
        for f in files:
            p = os.path.join(dirpath, f)
            with open(p, 'rb') as fh:
                out[os.path.relpath(p, root)] = fh.read()
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='plans-test-')
        self.root = os.path.join(os.path.realpath(self._tmp.name), 'proj')
        self.plans = os.path.join(self.root, 'docs', 'plans')
        os.makedirs(self.plans)
        self.env = dict(os.environ)
        self.env['GIT_CONFIG_GLOBAL'] = os.path.join(os.path.realpath(self._tmp.name), 'gitconfig')
        self.env['GIT_CONFIG_NOSYSTEM'] = '1'
        open(self.env['GIT_CONFIG_GLOBAL'], 'w').close()

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, slug, name, text):
        d = os.path.join(self.plans, slug)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name), 'w', encoding='utf-8') as f:
            f.write(text)

    def plan(self, slug, status, body, spec_more=None, spec=True):
        self.write(slug, 'checklist.md', HEADER.format(slug=slug, status=status) + body)
        if spec:
            self.write(slug, 'spec.md', SPEC.format(slug=slug, more=spec_more or ''))
        self.write(slug, 'context.md', '# context — %s\n\n## 원 요청\n\n요청.\n' % slug)

    def run_tool(self, *args, cwd=None):
        return subprocess.run([sys.executable, '-I', TOOL] + list(args), cwd=cwd or self.root,
                              env=self.env, capture_output=True, text=True)

    def status_json(self, slug):
        r = self.run_tool('status', slug, '--json')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, '')        # 경고(DeprecationWarning 등)도 새면 안 된다
        return json.loads(r.stdout)

    def git(self, *args, date=None):
        env = dict(self.env)
        if date:
            env['GIT_AUTHOR_DATE'] = env['GIT_COMMITTER_DATE'] = date
        r = subprocess.run([GIT, '-C', self.root] + list(args), env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout


class NewTest(Base):
    def test_creates_three_files_with_slug_and_date(self):
        r = self.run_tool('new', 'chat-panel-ai-bridge', '--date', '2026-12-08')
        self.assertEqual(r.returncode, 0, r.stderr)
        d = os.path.join(self.plans, 'chat-panel-ai-bridge')
        self.assertEqual(sorted(os.listdir(d)), ['checklist.md', 'context.md', 'spec.md'])
        for name in os.listdir(d):
            text = read(os.path.join(d, name))
            self.assertNotIn('{{', text, name)
            self.assertIn('chat-panel-ai-bridge', text.splitlines()[0], name)
        self.assertIn('**상태: 초안** · 시작 2026-12-08', read(os.path.join(d, 'checklist.md')))

    def test_fresh_skeleton_counts_no_checkbox_and_flags_guides(self):
        self.run_tool('new', 'fresh-plan')
        p = self.status_json('fresh-plan')
        self.assertEqual((p['status'], p['total'], p['conditions']), ('초안', 0, []))   # 안내 속 예시는 세지 않는다
        self.assertTrue(any('안내 주석' in w for w in p['warnings']), p['warnings'])

    def test_creates_docs_plans_when_missing(self):
        shutil.rmtree(os.path.join(self.root, 'docs'))
        self.assertEqual(self.run_tool('new', 'first-plan').returncode, 0)
        self.assertTrue(os.path.isfile(os.path.join(self.plans, 'first-plan', 'spec.md')))

    def test_refuses_existing_folder_and_changes_nothing(self):
        self.plan('taken-name', '진행 중', '\n## 할 일\n\n- [ ] 하나\n')
        before = snapshot(self.root)
        r = self.run_tool('new', 'taken-name')
        self.assertEqual(r.returncode, 3)
        self.assertIn('이미 있어서', r.stderr)
        self.assertEqual(snapshot(self.root), before)

    def test_refuses_folder_holding_only_another_file(self):
        self.write('half-made', 'notes.txt', '메모')
        before = snapshot(self.root)
        self.assertEqual(self.run_tool('new', 'half-made').returncode, 3)
        self.assertEqual(snapshot(self.root), before)

    def test_fills_empty_existing_folder(self):
        os.makedirs(os.path.join(self.plans, 'empty-one'))
        self.assertEqual(self.run_tool('new', 'empty-one').returncode, 0)
        self.assertEqual(len(os.listdir(os.path.join(self.plans, 'empty-one'))), 3)

    def test_rejects_bad_slug_and_date(self):
        for bad in ('Chat-Panel', 'chat_panel', '계획', 'a--b', '-lead', 'fix', 'refactor', 'x' * 61):
            r = self.run_tool('new', bad)
            self.assertEqual(r.returncode, 2, bad)
        self.assertEqual(self.run_tool('new', 'ok-name', '--date', '12/08').returncode, 2)
        self.assertEqual(os.listdir(self.plans), [])

    def test_root_option_wins_over_cwd(self):
        other = os.path.join(os.path.dirname(self.root), 'other')
        os.makedirs(other)
        self.assertEqual(self.run_tool('new', 'elsewhere', '--root', other).returncode, 0)
        self.assertTrue(os.path.isdir(os.path.join(other, 'docs', 'plans', 'elsewhere')))
        self.assertEqual(os.listdir(self.plans), [])


class StatusTest(Base):
    BODY = """
## 할 일

### 1. 구현 — 끝나면: 시험 통과

- [x] 만료 검사 추가 — 근거: 커밋 a1b2c3d
- [ ] 문서 고치기

## 검증 — spec.md 완료 조건

- [x] D1 — 근거: `make test` 12개 통과

## 사람이 확인할 것

- [ ] D2 — 폰에서 알람이 울리는지

## 미룬 것

없음

## 마감

- 결과:
"""

    def test_counts_by_section_and_maps_conditions(self):
        self.plan('alarm', '진행 중', self.BODY)
        p = self.status_json('alarm')
        self.assertEqual((p['status'], p['started'], p['checked'], p['total'], p['human_left']),
                         ('진행 중', '2026-12-01', 2, 4, 1))
        by_title = {s['title']: (s['kind'], s['checked'], s['total']) for s in p['sections']}
        self.assertEqual(by_title['할 일'], ('todo', 1, 2))
        self.assertEqual(by_title['검증 — spec.md 완료 조건'], ('verify', 1, 1))
        self.assertEqual(by_title['사람이 확인할 것'], ('human', 0, 1))
        self.assertEqual([(c['id'], c['state']) for c in p['conditions']],
                         [('D1', '확인됨'), ('D2', '사람 확인 대기')])
        self.assertEqual(p['now'][0].strip(), '- 다음 할 일: 2단계')
        self.assertEqual(p['warnings'], [])

    def test_text_output_and_slug_given_as_path(self):
        self.plan('alarm', '진행 중', self.BODY)
        for arg in ('alarm', 'docs/plans/alarm', 'docs/plans/alarm/', os.path.join(self.plans, 'alarm')):
            r = self.run_tool('status', arg)
            self.assertEqual(r.returncode, 0, arg)
            self.assertIn('alarm — 진행 중', r.stdout)
            self.assertIn('남은 항목 2개', r.stdout)
            self.assertIn('[사람이 확인할 것] D2', r.stdout)

    def test_missing_plan_exits_3_with_near_names(self):
        self.plan('alarm-volume', '진행 중', self.BODY)
        r = self.run_tool('status', 'alarm-volum')
        self.assertEqual(r.returncode, 3)
        self.assertIn('alarm-volume', r.stderr)

    def test_condition_without_line_and_line_without_condition(self):
        body = self.BODY.replace('- [x] D1 — 근거: `make test` 12개 통과', '- [ ] D9 — 근거:')
        self.plan('drift', '진행 중', body, spec_more='- D3. 문서가 맞다 — 확인: `grep` → 1줄\n')
        p = self.status_json('drift')
        self.assertEqual([(c['id'], c['state']) for c in p['conditions']],
                         [('D1', '없음'), ('D2', '사람 확인 대기'), ('D3', '없음')])
        self.assertTrue(any('D1, D3' in w and '받지 않음' in w for w in p['warnings']), p['warnings'])
        self.assertTrue(any('D9' in w and '완료 조건에 없음' in w for w in p['warnings']), p['warnings'])

    def test_checked_condition_without_evidence_is_flagged(self):
        for line in ('- [x] D1 — 근거:', '- [x] D1', '- [x] **D1** — 근거: '):
            self.plan('noproof', '진행 중', self.BODY.replace('- [x] D1 — 근거: `make test` 12개 통과', line))
            p = self.status_json('noproof')
            self.assertTrue(any('D1' in w and '근거가 비어' in w for w in p['warnings']), (line, p['warnings']))

    def test_several_conditions_on_one_line(self):
        body = self.BODY.replace('- [x] D1 — 근거: `make test` 12개 통과', '- [x] D1, D3 — 근거: `make test` 통과')
        self.plan('pair', '진행 중', body, spec_more='- D3. 회귀가 없다 — 확인: `make test` → 실패 0\n')
        p = self.status_json('pair')
        self.assertEqual([c['state'] for c in p['conditions']], ['확인됨', '사람 확인 대기', '확인됨'])
        self.assertEqual(p['warnings'], [])

    def test_status_drift_warnings(self):
        done = self.BODY.replace('- [ ] 문서 고치기', '- [x] 문서 고치기 — 근거: 커밋 b2')
        self.plan('only-human', '진행 중', done)
        self.assertTrue(any('사람 확인 1개만 남음' in w for w in self.status_json('only-human')['warnings']))

        alldone = done.replace('- [ ] D2', '- [x] D2')
        self.plan('all-checked', '진행 중', alldone)
        self.assertTrue(any('다 체크됐는데' in w for w in self.status_json('all-checked')['warnings']))

        self.plan('closed-early', '완료', self.BODY)
        ws = self.status_json('closed-early')['warnings']
        self.assertTrue(any('완료인데' in w and '2개' in w for w in ws), ws)
        self.assertTrue(any('마감 절의 결과가 비어' in w for w in ws), ws)

        self.plan('closed-ok', '완료', alldone.replace('- 결과:', '- 결과: 알람이 울린다'))
        self.assertEqual(self.status_json('closed-ok')['warnings'], [])

        self.plan('waiting', '확인 대기', done)
        self.assertEqual(self.status_json('waiting')['warnings'], [])

    def test_comments_and_code_blocks_are_not_counted(self):
        body = """
## 할 일

<!-- 안내: 예시
- [ ] 주석 안의 예시 -->

```markdown
- [ ] 코드 블록 안의 예시
```

- [ ] 진짜 항목
- [링크](https://example.com) 는 체크박스가 아니다
- [x](https://example.com) 도 아니다
"""
        self.plan('noise', '진행 중', body, spec=False)
        p = self.status_json('noise')
        self.assertEqual((p['checked'], p['total']), (0, 1))
        self.assertTrue(any('안내 주석이 1개' in w for w in p['warnings']), p['warnings'])

    def test_undecided_marker_counts_only_real_ones(self):
        self.plan('undecided', '진행 중', '\n## 할 일\n\n- [ ] 하나\n', spec=False)
        self.write('undecided', 'context.md', '표기는 `[미정]` 으로 한다. 안내 주석은 `<!-- 안내: … -->` 다.\n')
        self.assertEqual(self.status_json('undecided')['warnings'], [])
        self.write('undecided', 'context.md', '저장 위치는 [미정] — 사용자가 정한다.\n포트는 TBD.\n')
        ws = self.status_json('undecided')['warnings']
        self.assertTrue(any('2곳' in w for w in ws), ws)

    def test_reading_never_writes(self):
        self.plan('alarm', '진행 중', self.BODY)
        before = snapshot(self.root)
        self.run_tool('status', 'alarm')
        self.run_tool('status', 'alarm', '--json')
        self.run_tool('list', '--all')
        self.run_tool('list', '--json')
        self.assertEqual(snapshot(self.root), before)


class ParseTest(unittest.TestCase):
    def test_status_line_shapes(self):
        cases = {
            '> **상태: 진행 중** · 시작 2026-12-08': ('진행 중', '2026-12-08'),
            '> **상태: 확인 대기** · 시작 2026-11-30': ('확인 대기', '2026-11-30'),
            '## 상태: 완료 (2026-08-30)': ('완료', None),
            '상태: 진행중': ('진행 중', None),
            '상태: 구현 완료, 리뷰 대기': ('구현 완료, 리뷰 대기', None),     # 모르는 값은 적힌 대로
            '> 상태: 보류.': ('보류', None),
            '**상태：중단**': ('중단', None),
        }
        for line, want in cases.items():
            self.assertEqual(PLANS.parse_status('# 제목\n\n' + line + '\n'), want, line)

    def test_lines_that_are_not_a_status(self):
        for line in ('- [ ] 상태: 값 확인하기', '현재 상태: 미구현', '> 상태 값: 초안 → 진행 중', '| 상태 | 설명 |'):
            self.assertEqual(PLANS.parse_status(line + '\n'), (None, None), line)

    def test_status_is_looked_for_only_near_the_top(self):
        self.assertEqual(PLANS.parse_status('\n' * 40 + '상태: 완료\n'), (None, None))

    def test_checkbox_marks(self):
        text = '## 작업\n- [ ] 가\n- [x] 나\n* [X] 다\n1. [ ] 라\n- [>] 진행중 표시\n- [] 붙여 쓴 것\n-[ ] 띄어쓰기 없음\n'
        (s,) = PLANS.parse_sections(text)
        self.assertEqual([(i['checked'], i['text']) for i in s['items']],
                         [(False, '가'), (True, '나'), (True, '다'), (False, '라'), (False, '진행중 표시')])

    def test_third_level_headings_stay_in_their_section(self):
        text = '## 할 일\n### 1. 하나\n- [x] 가\n### 2. 둘\n- [ ] 나\n## 검증\n- [ ] D1\n'
        self.assertEqual([(s['title'], len(s['items'])) for s in PLANS.parse_sections(text)],
                         [('할 일', 2), ('검증', 1)])


class ListTest(Base):
    def test_missing_plans_dir_exits_3(self):
        shutil.rmtree(self.plans)
        r = self.run_tool('list')
        self.assertEqual(r.returncode, 3)
        self.assertIn('docs/plans 가 없어', r.stderr)

    def test_empty_plans_dir(self):
        r = self.run_tool('list')
        self.assertEqual(r.returncode, 0)
        self.assertIn('열린 계획 0개', r.stdout)

    def fill(self):
        todo = '\n## 할 일\n\n- [x] 가 — 근거: 커밋 a1\n- [ ] 나\n'
        self.plan('b-working', '진행 중', todo, spec=False)
        self.plan('a-draft', '초안', '\n## 할 일\n\n- [ ] 가\n', spec=False)
        self.plan('c-waiting', '확인 대기', '\n## 할 일\n\n- [x] 가 — 근거: 커밋 a1\n\n## 사람이 확인할 것\n\n- [ ] 화면 확인\n', spec=False)
        self.plan('d-done', '완료', '\n## 할 일\n\n- [x] 가 — 근거: 커밋 a1\n\n## 마감\n\n- 결과: 됐다\n', spec=False)
        self.plan('e-stopped', '중단', '\n## 할 일\n\n- [ ] 가\n\n## 마감\n\n- 결과: 방향이 바뀌어 멈춤\n', spec=False)
        self.plan('f-odd', '보류', '\n## 할 일\n\n- [ ] 가\n', spec=False)
        # 예전 형식들
        self.write('g-old-open', 'checklist.md', '# checklist — g\n\n> 작업하면서 AI 가 순서대로 체크한다.\n\n## 0. 준비\n- [x] 읽기\n## 1. 구현\n- [ ] 만들기\n')
        self.write('h-old-done', 'checklist.md', '# checklist — h\n\n## 1. 구현\n- [x] 만들기\n')
        self.write('i-design-only', 'plan.md', '# 설계\n\n## 목표\n\n글만 있다.\n')
        self.write('j-single-file', 'plan.md', '# 계획\n\n## 완료 조건\n\n- [x] 하나\n- [ ] 둘\n')
        with open(os.path.join(self.plans, 'README.md'), 'w') as f:
            f.write('# plans\n')

    def test_default_shows_open_plans_in_attention_order(self):
        self.fill()
        r = self.run_tool('list', '--json')
        self.assertEqual(r.returncode, 0, r.stderr)
        got = [(p['slug'], p['status']) for p in json.loads(r.stdout)['plans']]
        self.assertEqual(got[:3], [('c-waiting', '확인 대기'), ('b-working', '진행 중'), ('a-draft', '초안')])
        self.assertEqual(sorted(got[3:]), [('f-odd', '보류'), ('g-old-open', '표시 없음'), ('j-single-file', '표시 없음')])

    def test_all_adds_closed_and_empty_folders(self):
        self.fill()
        plans = {p['slug']: p for p in json.loads(self.run_tool('list', '--all', '--json').stdout)['plans']}
        self.assertEqual(len(plans), 10)
        self.assertEqual({s: plans[s]['group'] for s in ('d-done', 'e-stopped', 'h-old-done', 'i-design-only')},
                         {'d-done': 'closed', 'e-stopped': 'closed', 'h-old-done': 'closed', 'i-design-only': 'empty'})
        self.assertEqual((plans['g-old-open']['checked'], plans['g-old-open']['total']), (1, 2))
        self.assertEqual(plans['g-old-open']['warnings'], [])       # 예전 형식에는 형식 경고를 내지 않는다

    def test_table_output(self):
        self.fill()
        r = self.run_tool('list')
        self.assertEqual((r.returncode, r.stderr), (0, ''))
        self.assertIn('열린 계획 6개 · 끝난 계획 3개 · 셀 것이 없는 폴더 1개', r.stdout)
        lines = [l for l in r.stdout.splitlines() if l.startswith('확인 대기')]
        self.assertEqual(len(lines), 1)
        self.assertIn('1/2', lines[0])
        self.assertIn('1개 남음', lines[0])
        self.assertNotIn('d-done', r.stdout)
        self.assertIn('d-done', self.run_tool('list', '--all').stdout)

    def test_korean_file_names_in_decomposed_form(self):
        # macOS 는 한글 파일 이름을 자모로 풀어(NFD) 돌려줄 수 있다
        name = unicodedata.normalize('NFD', '체크리스트.md')
        self.write('k-korean', name, '# 체크리스트\n\n## 상태: 완료 (2026-08-30)\n\n## 작업 목록\n\n- [x] 하나 [완료]\n- [>] 둘 [진행중]\n- [ ] 셋 [대기]\n')
        self.write('k-korean', unicodedata.normalize('NFD', '계획서.md'), '# 계획서\n\n## 목표\n\n- [ ] 체크리스트 밖의 체크박스\n')
        p = self.status_json('k-korean')
        self.assertEqual(p['files'], ['계획서.md', '체크리스트.md'])     # 합친 꼴(NFC)로 돌려준다
        # 체크리스트 파일을 알아봤으면 그 파일만 센다 — 못 알아보면 계획서의 체크박스까지 4개가 된다
        self.assertEqual((p['status'], p['checked'], p['total']), ('완료', 1, 3))
        self.assertEqual(p['conditions'], [])


@unittest.skipIf(GIT is None, 'git 없음')
class GitTest(Base):
    def setUp(self):
        super().setUp()
        self.git('init', '-q')
        self.git('config', 'user.name', '시험')
        self.git('config', 'user.email', 'test@example.invalid')

    def test_last_changed_comes_from_commit_date_until_edited(self):
        self.plan('alarm', '진행 중', '\n## 할 일\n\n- [ ] 가\n', spec=False)
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'plan', date='2026-11-03T10:00:00+09:00')
        p = self.status_json('alarm')
        self.assertEqual((p['last_changed'], p['uncommitted']), ('2026-11-03', False))

        self.write('alarm', 'context.md', '바뀜\n')
        os.utime(os.path.join(self.plans, 'alarm', 'context.md'), (1798000000, 1798000000))   # 2026-12-23 무렵
        p = self.status_json('alarm')
        self.assertTrue(p['uncommitted'])
        self.assertEqual(p['last_changed'][:7], '2026-12')

    def test_untracked_plan_is_marked_uncommitted(self):
        self.plan('tracked', '진행 중', '\n## 할 일\n\n- [ ] 가\n', spec=False)
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'plan', date='2026-11-03T10:00:00+09:00')
        self.plan('brand-new', '초안', '\n## 할 일\n\n- [ ] 가\n', spec=False)
        plans = {p['slug']: p for p in json.loads(self.run_tool('list', '--json').stdout)['plans']}
        self.assertEqual((plans['tracked']['uncommitted'], plans['brand-new']['uncommitted']), (False, True))
        self.assertIn('*', self.run_tool('list').stdout)

    def test_root_is_repo_top_even_from_a_subfolder(self):
        self.plan('alarm', '진행 중', '\n## 할 일\n\n- [ ] 가\n', spec=False)
        sub = os.path.join(self.root, 'src', 'deep')
        os.makedirs(sub)
        r = self.run_tool('list', cwd=sub)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('alarm', r.stdout)
        self.assertEqual(self.run_tool('new', 'from-subfolder', cwd=sub).returncode, 0)
        self.assertTrue(os.path.isdir(os.path.join(self.plans, 'from-subfolder')))
        self.assertFalse(os.path.exists(os.path.join(sub, 'docs')))


if __name__ == '__main__':
    unittest.main(verbosity=1)
