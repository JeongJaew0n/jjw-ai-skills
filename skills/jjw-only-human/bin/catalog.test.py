#!/usr/bin/env python3
"""catalog.py 시험. 임시 폴더의 가짜 목록·근거·개인 목록으로 돌고, 실제 저장소 목록은 check 만 읽는다.

  python3 -I catalog.test.py     전부 통과면 종료 0
"""

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.realpath(__file__))
TOOL = os.path.join(HERE, 'catalog.py')

FOUNDATIONS = textwrap.dedent('''\
    # 근거
    | ID | 내용 | 출처 | 확인 |
    |---|---|---|---|
    | F-01 | 귀속 | https://example.invalid/a | 원문 |
    | F-02 | 본인 | https://example.invalid/b | 원문 |
    ''')


def entry(id_, title='제목', **over):
    fields = {
        '근본': '책임 · 동의·가치', '종류': '하면 안 됨', '만나는 곳': '로그인 화면', 'AI 가 할 일': '준비',
        '넘길 때': '주소', '끝난 뒤 확인': '읽기', '근거': 'F-01, F-02', '확인일': '2026-12-01',
        '다시 볼 조건': '정책이 바뀌면',
    }
    fields.update(over)
    lines = [f'### {id_} {title}'] + [f'- {k}: {v}' for k, v in fields.items() if v is not None]
    return '\n'.join(lines) + '\n'


GOOD = '# 목록\n\n```\n### OH-NN 형식 예시\n- 근본: 아무거나\n```\n\n' + entry('OH-01', 'OAuth 동의') + '\n' + \
    entry('OH-02', '폰 잠금 해제', 종류='설계상 못 함', 근본='현장 · 본인', **{'만나는 곳': 'adb 잠금 화면'}) + '\n' + \
    entry('OH-03', '화면 판정', 종류='아직 못 함', 근본='능력 · 현장', 확인일='2026-09-01',
          **{'능력 확인': 'Opus 5.5 · computer use · 2026-09-01 · 실패'})


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.catalog = self.write('catalog.md', GOOD)
        self.found = self.write('foundations.md', FOUNDATIONS)
        self.local = os.path.join(self.tmp.name, 'local.md')   # 기본은 없음

    def write(self, name, text):
        path = os.path.join(self.tmp.name, name)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        return path

    def run_tool(self, *args, catalog=None):
        env = {'PATH': '/usr/bin:/bin', 'HOME': self.tmp.name, 'LANG': 'C.UTF-8',
               'ONLY_HUMAN_CATALOG': catalog or self.catalog, 'ONLY_HUMAN_FOUNDATIONS': self.found,
               'ONLY_HUMAN_LOCAL': self.local}
        return subprocess.run([sys.executable, '-I', TOOL, *args], capture_output=True, text=True, env=env,
                              timeout=30)


class ReadTest(Base):
    def test_list_skips_code_fence_example(self):
        r = self.run_tool('list')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([l.split()[0] for l in r.stdout.splitlines()], ['OH-01', 'OH-02', 'OH-03'])

    def test_list_kind_filter_and_bad_kind(self):
        r = self.run_tool('list', '--kind', '설계상 못 함')
        self.assertEqual([l.split()[0] for l in r.stdout.splitlines()], ['OH-02'])
        self.assertEqual(self.run_tool('list', '--kind', '아무거나').returncode, 2)

    def test_list_json(self):
        import json
        rows = json.loads(self.run_tool('list', '--json').stdout)
        self.assertEqual(rows[0]['id'], 'OH-01')
        self.assertEqual(rows[0]['근거'], 'F-01, F-02')

    def test_find_requires_all_words_case_insensitive(self):
        r = self.run_tool('find', 'oauth')
        self.assertEqual(r.returncode, 0)
        self.assertIn('OH-01', r.stdout)
        r = self.run_tool('find', 'adb', '잠금')
        self.assertIn('OH-02', r.stdout)
        self.assertNotIn('OH-01', r.stdout)

    def test_find_nothing_exits_3(self):
        r = self.run_tool('find', '없는낱말')
        self.assertEqual(r.returncode, 3)
        self.assertIn('판정 기준', r.stderr)

    def test_show(self):
        r = self.run_tool('show', 'OH-02')
        self.assertEqual(r.returncode, 0)
        self.assertTrue(r.stdout.startswith('### OH-02 폰 잠금 해제'))
        self.assertNotIn('OH-03', r.stdout)
        self.assertEqual(self.run_tool('show', 'OH-99').returncode, 3)

    def test_missing_catalog_exits_2(self):
        r = self.run_tool('list', catalog=os.path.join(self.tmp.name, 'nope.md'))
        self.assertEqual(r.returncode, 2)

    def test_local_catalog_is_merged(self):
        self.write('local.md', entry('L-01', '내 회사 VPN 로그인'))
        r = self.run_tool('find', 'VPN')
        self.assertIn('L-01', r.stdout)
        self.assertEqual(self.run_tool('check').returncode, 0)


class CheckTest(Base):
    def check(self, text):
        self.write('catalog.md', text)
        return self.run_tool('check')

    def test_good_catalog_passes(self):
        r = self.run_tool('check')
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('문제 없음', r.stdout)

    def test_missing_field(self):
        r = self.check(entry('OH-01', **{'넘길 때': None}))
        self.assertEqual(r.returncode, 1)
        self.assertIn('"넘길 때" 가 비어 있음', r.stdout)

    def test_bad_kind_and_root(self):
        r = self.check(entry('OH-01', 종류='귀찮음', 근본='책임 · 기분'))
        self.assertIn('종류 "귀찮음"', r.stdout)
        self.assertIn('근본 "기분"', r.stdout)

    def test_joined_middle_dot_is_one_root(self):
        # '동의·가치' 는 한 근본이고, ' · ' 로 나눈 것만 여럿이다
        self.assertEqual(self.check(entry('OH-01', 근본='동의·가치')).returncode, 0)

    def test_capability_entry_needs_evidence_and_root(self):
        r = self.check(entry('OH-01', 종류='아직 못 함', 근본='현장'))
        self.assertIn('"능력 확인"', r.stdout)
        self.assertIn('근본에 "능력"', r.stdout)

    def test_unknown_or_malformed_foundation(self):
        r = self.check(entry('OH-01', 근거='F-01, F-77, 조문'))
        self.assertIn('F-77 가 foundations.md 에 없음', r.stdout)
        self.assertIn('"조문" 는 F-NN', r.stdout)

    def test_dates(self):
        self.assertIn('YYYY-MM-DD', self.check(entry('OH-01', 확인일='12월 1일')).stdout)
        self.assertIn('미래', self.check(entry('OH-01', 확인일='2999-01-01')).stdout)

    def test_duplicate_and_wrong_prefix(self):
        r = self.check(entry('OH-01') + entry('OH-01'))
        self.assertIn('ID 가 겹침', r.stdout)
        self.write('local.md', entry('OH-05', '개인 목록인데 OH'))
        self.write('catalog.md', GOOD)
        self.assertIn('L- 로 시작', self.run_tool('check').stdout)

    def test_empty_catalog(self):
        self.assertIn('항목이 하나도 없음', self.check('# 비어 있음\n').stdout)

    def test_missing_foundations(self):
        os.remove(self.found)
        r = self.run_tool('check')
        self.assertEqual(r.returncode, 1)
        self.assertIn('근거 파일', r.stdout)


class StaleTest(Base):
    def test_capability_entry_expires_after_90_days(self):
        r = self.run_tool('stale', '--today', '2026-11-30')     # OH-03 확인일 2026-09-01 → 90일
        self.assertIn('OH-03', r.stdout)
        self.assertNotIn('OH-01', r.stdout)
        self.assertIn('기한 90일', r.stdout)

    def test_not_due_yet(self):
        r = self.run_tool('stale', '--today', '2026-11-29')
        self.assertIn('다시 볼 항목 없음', r.stdout)

    def test_other_entries_expire_after_a_year(self):
        r = self.run_tool('stale', '--today', '2027-12-01')
        self.assertIn('OH-01', r.stdout)
        self.assertIn('기한 365일', r.stdout)
        self.assertIn('다시 볼 조건: 정책이 바뀌면', r.stdout)

    def test_bad_today(self):
        self.assertEqual(self.run_tool('stale', '--today', 'tomorrow').returncode, 2)


class RealCatalogTest(unittest.TestCase):
    """저장소의 실제 목록이 형식을 지키고, 요청받은 사례가 다 들어 있는지."""

    def run_real(self, *args):
        env = {'PATH': '/usr/bin:/bin', 'HOME': tempfile.gettempdir(), 'LANG': 'C.UTF-8',
               'ONLY_HUMAN_LOCAL': os.path.join(tempfile.gettempdir(), 'no-such-only-human.md')}
        return subprocess.run([sys.executable, '-I', TOOL, *args], capture_output=True, text=True, env=env,
                              timeout=30)

    def test_real_catalog_passes_check(self):
        r = self.run_real('check')
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_requested_cases_are_findable(self):
        for words in (['OAuth', '동의'], ['로그인'], ['잠금'], ['앱', '지우기'], ['권한'], ['공개', '배포'],
                      ['비밀번호'], ['눈']):
            with self.subTest(words=words):
                self.assertEqual(self.run_real('find', *words).returncode, 0)


if __name__ == '__main__':
    unittest.main()
