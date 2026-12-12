#!/usr/bin/env -S python3 -I
"""catalog — "사람만 하는 일" 목록을 찾고, 형식과 낡은 항목을 점검한다. 읽기만 한다.

  catalog.py list [--kind 종류] [--json]   항목 표
  catalog.py find <낱말>...                모든 낱말이 들어 있는 항목 (없으면 종료 3)
  catalog.py show <ID>                     항목 하나 원문 (없으면 종료 3)
  catalog.py check                         형식 점검 (문제가 있으면 종료 1)
  catalog.py stale [--today YYYY-MM-DD]    다시 볼 때가 된 항목

목록은 저장소의 references/catalog.md 와, 있으면 개인 목록 ~/.claude/only-human.local.md 를 함께 읽는다.
경로는 환경변수로 바꿀 수 있다(시험용): ONLY_HUMAN_CATALOG, ONLY_HUMAN_FOUNDATIONS, ONLY_HUMAN_LOCAL.
"""

import argparse
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
REFS = os.path.join(os.path.dirname(HERE), 'references')
CATALOG = os.environ.get('ONLY_HUMAN_CATALOG', os.path.join(REFS, 'catalog.md'))
FOUNDATIONS = os.environ.get('ONLY_HUMAN_FOUNDATIONS', os.path.join(REFS, 'foundations.md'))
LOCAL = os.environ.get('ONLY_HUMAN_LOCAL', os.path.expanduser('~/.claude/only-human.local.md'))

ROOTS = ['책임', '본인', '동의·가치', '되돌림', '현장', '능력']
KINDS = ['설계상 못 함', '하면 안 됨', '사람이 정함', '아직 못 함', '사람 몫 아님']
REQUIRED = ['근본', '종류', '만나는 곳', 'AI 가 할 일', '넘길 때', '끝난 뒤 확인', '근거', '확인일', '다시 볼 조건']
# 능력 때문에 사람에게 넘긴 항목은 모델이 바뀌면 틀린다. METR 기준 작업 길이가 약 3.6개월마다 두 배(F-31).
STALE_DAYS = {'아직 못 함': 90}
STALE_DAYS_DEFAULT = 365

HEAD = re.compile(r'^### ((?:OH|L)-\d+)\s+(.+?)\s*$')
FIELD = re.compile(r'^- ([^:]+?):\s*(.*)$')
FOUNDATION_ID = re.compile(r'^\|\s*(F-\d+)\s*\|', re.M)


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def parse(text, source):
    """### ID 제목 과 그 아래 '- 키: 값' 줄들을 항목으로 묶는다. 코드 블록 안은 건너뛴다."""
    entries, cur, fence = [], None, False
    for no, line in enumerate(text.splitlines(), 1):
        if line.startswith('```'):
            fence = not fence
            continue
        if fence:
            continue
        m = HEAD.match(line)
        if m:
            cur = {'id': m.group(1), 'title': m.group(2), 'fields': {}, 'source': source, 'line': no,
                   'raw': [line]}
            entries.append(cur)
            continue
        if line.startswith('#'):
            cur = None
            continue
        if cur is None:
            continue
        cur['raw'].append(line)
        f = FIELD.match(line)
        if f:
            cur['fields'][f.group(1).strip()] = f.group(2).strip()
    for e in entries:
        while e['raw'] and not e['raw'][-1].strip():
            e['raw'].pop()
    return entries


def load():
    """(항목들, 불러온 파일들). 저장소 목록은 꼭 있어야 하고 개인 목록은 없어도 된다."""
    if not os.path.isfile(CATALOG):
        print(f'목록이 없어: {CATALOG}', file=sys.stderr)
        sys.exit(2)
    entries = parse(read(CATALOG), 'repo')
    files = [CATALOG]
    if os.path.isfile(LOCAL):
        entries += parse(read(LOCAL), 'local')
        files.append(LOCAL)
    return entries, files


def split_list(value, sep):
    return [v.strip() for v in re.split(sep, value) if v.strip()]


def roots_of(e):
    # 근본끼리는 ' · '(앞뒤 공백)로 나눈다. '동의·가치' 처럼 붙여 쓴 가운뎃점은 한 낱말이다.
    return split_list(e['fields'].get('근본', ''), r'\s+·\s+')


def parse_date(value):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value or ''):
        return None
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        return None


# ---------------------------------------------------------------- commands
def cmd_list(a):
    entries, _ = load()
    if a.kind:
        if a.kind not in KINDS:
            print(f"종류는 {' | '.join(KINDS)} 중 하나야", file=sys.stderr)
            return 2
        entries = [e for e in entries if e['fields'].get('종류') == a.kind]
    if a.json:
        print(json.dumps([{'id': e['id'], 'title': e['title'], **e['fields']} for e in entries],
                         ensure_ascii=False, indent=2))
        return 0
    for e in entries:
        f = e['fields']
        print(f"{e['id']:7} {f.get('종류', '?'):8}  {f.get('근본', '?'):18}  {e['title']}")
    return 0


def cmd_find(a):
    entries, _ = load()
    words = [w.lower() for w in a.words]
    hits = [e for e in entries if all(w in '\n'.join(e['raw']).lower() for w in words)]
    if not hits:
        print('찾은 항목 없음. 목록에 없는 일이면 SKILL.md 의 판정 기준으로 따져 봐.', file=sys.stderr)
        return 3
    for e in hits:
        f = e['fields']
        print(f"{e['id']:7} {f.get('종류', '?'):8}  {e['title']}")
        print(f"        만나는 곳: {f.get('만나는 곳', '')}")
    return 0


def cmd_show(a):
    entries, _ = load()
    for e in entries:
        if e['id'] == a.id:
            print('\n'.join(e['raw']))
            return 0
    print(f'없는 ID: {a.id}', file=sys.stderr)
    return 3


def problems_of(entries, foundation_ids, today):
    out, seen = [], {}
    for e in entries:
        where = f"{e['id']} ({os.path.basename(CATALOG) if e['source'] == 'repo' else LOCAL}:{e['line']})"
        if e['id'] in seen:
            out.append(f'{where}: ID 가 겹침')
        seen[e['id']] = True
        prefix = 'OH-' if e['source'] == 'repo' else 'L-'
        if not e['id'].startswith(prefix):
            out.append(f'{where}: 이 파일의 ID 는 {prefix} 로 시작해야 해')
        f = e['fields']
        for key in REQUIRED:
            if not f.get(key):
                out.append(f'{where}: "{key}" 가 비어 있음')
        kind = f.get('종류')
        if kind and kind not in KINDS:
            out.append(f'{where}: 종류 "{kind}" 는 {" | ".join(KINDS)} 중 하나여야 해')
        if kind == '아직 못 함' and not f.get('능력 확인'):
            out.append(f'{where}: 종류가 "아직 못 함" 이면 "능력 확인"(모델·도구·날짜·시도 결과)이 있어야 해')
        for root in roots_of(e):
            if root not in ROOTS:
                out.append(f'{where}: 근본 "{root}" 는 {" | ".join(ROOTS)} 중에서 골라')
        if kind == '아직 못 함' and '능력' not in f.get('근본', ''):
            out.append(f'{where}: 종류가 "아직 못 함" 이면 근본에 "능력" 이 있어야 해')
        for ref in split_list(f.get('근거', ''), r'[,\s]+'):
            if not re.fullmatch(r'F-\d+', ref):
                out.append(f'{where}: 근거 "{ref}" 는 F-NN 형식이어야 해')
            elif ref not in foundation_ids:
                out.append(f'{where}: 근거 {ref} 가 foundations.md 에 없음')
        d = parse_date(f.get('확인일', ''))
        if f.get('확인일') and d is None:
            out.append(f'{where}: 확인일은 YYYY-MM-DD')
        elif d and d > today:
            out.append(f'{where}: 확인일이 미래야')
    return out


def cmd_check(a):
    entries, files = load()
    foundation_ids = set(FOUNDATION_ID.findall(read(FOUNDATIONS))) if os.path.isfile(FOUNDATIONS) else set()
    problems = [] if foundation_ids else [f'근거 파일이 없거나 F-NN 이 없음: {FOUNDATIONS}']
    if not entries:
        problems.append('항목이 하나도 없음')
    problems += problems_of(entries, foundation_ids, datetime.date.today())
    for p in problems:
        print('- ' + p)
    print(f"항목 {len(entries)}개 ({', '.join(files)}) — " + ('문제 없음' if not problems else f'{len(problems)}건'))
    return 1 if problems else 0


def cmd_stale(a):
    entries, _ = load()
    today = parse_date(a.today) if a.today else datetime.date.today()
    if today is None:
        print('--today 는 YYYY-MM-DD', file=sys.stderr)
        return 2
    due = []
    for e in entries:
        f = e['fields']
        d = parse_date(f.get('확인일', ''))
        limit = STALE_DAYS.get(f.get('종류'), STALE_DAYS_DEFAULT)
        if d is None or (today - d).days >= limit:
            due.append((e, d, limit))
    if not due:
        print('다시 볼 항목 없음')
        return 0
    for e, d, limit in due:
        age = f'{(today - d).days}일 지남' if d else '확인일 없음'
        print(f"{e['id']:7} {e['fields'].get('종류', '?'):8}  {e['title']}  ({age}, 기한 {limit}일)")
        print(f"        다시 볼 조건: {e['fields'].get('다시 볼 조건', '')}")
    print('\n다시 볼 때는 foundations.md 의 출처를 다시 열고, 능력 항목은 해가 없는 방법으로 실제로 시도해 봐.')
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description='"사람만 하는 일" 목록 찾기와 점검 (읽기만)')
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('list')
    s.add_argument('--kind')
    s.add_argument('--json', action='store_true')
    s = sub.add_parser('find')
    s.add_argument('words', nargs='+')
    s = sub.add_parser('show')
    s.add_argument('id')
    sub.add_parser('check')
    s = sub.add_parser('stale')
    s.add_argument('--today')
    a = p.parse_args(argv)
    return {'list': cmd_list, 'find': cmd_find, 'show': cmd_show, 'check': cmd_check, 'stale': cmd_stale}[a.cmd](a)


if __name__ == '__main__':
    sys.exit(main())
