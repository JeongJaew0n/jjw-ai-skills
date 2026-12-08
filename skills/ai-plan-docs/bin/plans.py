#!/usr/bin/env python3
"""plans — docs/plans/<slug>/ 에 쌓인 계획 폴더를 세고(list·status), 새 폴더의 뼈대를 만든다(new).

진행률·남은 확인·마지막 변경일은 파일에 손으로 적어 두면 실제와 어긋난다. 그래서 적지 않고 여기서 센다.
판단이 필요한 일(계획에 무엇을 적을지, 상태를 무엇으로 바꿀지)은 하지 않는다. 그건 AI 와 사람이 한다.

  list     열린 계획을 표로 보여준다. --all 이면 끝난 것과 셀 것이 없는 폴더까지. 읽기만 한다
  status   계획 하나의 상태·체크·완료 조건·남은 항목을 보여준다. 읽기만 한다
  new      템플릿으로 세 파일의 뼈대를 만든다. 이미 있는 폴더는 건드리지 않는다

예전 형식(상태 줄이 없는 checklist.md, 체크리스트.md, plan.md 한 파일)도 죽지 않고 센다.
다만 상태·완료 조건 대조는 새 형식에서만 한다.

종료 코드: 0 정상 · 2 인자 오류 · 3 대상이 없음(list·status) 또는 이미 있음(new) · 4 템플릿 없음
"""

import argparse
import datetime
import difflib
import json
import os
import re
import subprocess
import sys
import unicodedata

OPEN = ('확인 대기', '진행 중', '초안')
CLOSED = ('완료', '중단')
NO_STATUS = '표시 없음'
CHECKLIST_NAMES = ('checklist.md', '체크리스트.md')
SPEC_NAMES = ('spec.md', '계획서.md')
TEMPLATE_NAMES = ('spec.md', 'context.md', 'checklist.md')
# 이것만으로는 무슨 작업인지 알 수 없는 이름
VAGUE_SLUGS = {
    'fix', 'bug', 'bugfix', 'refactor', 'update', 'cleanup', 'feature', 'plan', 'task', 'work',
    'misc', 'temp', 'tmp', 'test', 'wip', 'todo', 'improve', 'change', 'changes', 'new',
}
SLUG_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
CHECKBOX_RE = re.compile(r'^\s*(?:[-*+]|\d+[.)])\s+\[([ xX>~-])\](?:\s+(.*))?$')
HEADING_RE = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
STATUS_RE = re.compile(r'^상태\s*[:：]\s*(.+)$')
DATE_RE = re.compile(r'\d{4}-\d{2}-\d{2}')
COMMENT_RE = re.compile(r'<!--.*?-->', re.S)
GUIDE_RE = re.compile(r'^[ \t]*<!-- 안내', re.M)      # 템플릿의 안내 주석은 늘 줄 머리에서 시작한다
INLINE_CODE_RE = re.compile(r'`[^`\n]*`')


def nfc(s):
    return unicodedata.normalize('NFC', s)


def read_text(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return ''


def body_lines(text):
    """주석(<!-- -->)과 코드 블록(``` · ~~~) 밖의 줄만. 템플릿 안내 속 예시 체크박스를 세지 않으려는 것."""
    fence = None
    for line in COMMENT_RE.sub('', text).splitlines():
        s = line.strip()
        if fence:
            if s.startswith(fence):
                fence = None
            continue
        if s.startswith('```') or s.startswith('~~~'):
            fence = s[:3]
            continue
        yield line


def parse_sections(text):
    """`##` 제목 단위로 체크박스를 모은다. `###` 아래 항목은 그 위 `##` 에 속한다."""
    sections = []
    cur = {'title': '(머리말)', 'items': [], 'lines': []}
    for line in body_lines(text):
        h = HEADING_RE.match(line)
        if h and len(h.group(1)) <= 2:
            if len(h.group(1)) == 2:
                sections.append(cur)
                cur = {'title': h.group(2), 'items': [], 'lines': []}
            continue
        cur['lines'].append(line)
        m = CHECKBOX_RE.match(line)
        if m:
            cur['items'].append({'checked': m.group(1) in 'xX', 'text': (m.group(2) or '').strip()})
    sections.append(cur)
    return [s for s in sections if s['items'] or s['title'] != '(머리말)']


def section_kind(title):
    t = re.sub(r'^[\d.\s]+', '', title)
    if t.startswith('사람이 확인할 것'):
        return 'human'
    if t.startswith('검증'):
        return 'verify'
    if t.startswith('지금 상태'):
        return 'now'
    if t.startswith('마감'):
        return 'close'
    return 'todo'


def parse_status(text):
    """첫머리 30줄에서 `상태: <값>` 한 줄을 찾는다. (값, 시작일) — 없으면 (None, None)."""
    for line in text.splitlines()[:30]:
        cleaned = line.lstrip(' \t>#*-')
        m = STATUS_RE.match(cleaned)
        if not m:
            continue
        value = re.split(r'[*·|(]|\s{2,}', m.group(1))[0].strip(' .,;')
        value = {'진행중': '진행 중', '확인대기': '확인 대기'}.get(value, value)
        started = None
        s = re.search(r'시작\s*(\d{4}-\d{2}-\d{2})', cleaned)
        if s:
            started = s.group(1)
        return (value or None), started
    return None, None


def d_ids_of(text):
    """줄 머리의 완료 조건 번호들. 'D1, D2 — …' 면 ['D1', 'D2']."""
    t = text.lstrip('*_` ')
    if not re.match(r'D\d+\b', t):
        return []
    head = re.split(r'\s[—–-]\s|[:.]\s|\*\*', t, maxsplit=1)[0]
    return re.findall(r'D\d+', head)


def spec_d_ids(text):
    ids, inside = [], False
    for line in body_lines(text):
        h = HEADING_RE.match(line)
        if h:
            if len(h.group(1)) <= 2:
                inside = h.group(2).startswith('완료 조건')
            continue
        if not inside:
            continue
        m = re.match(r'^\s*(?:[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s+)?(.*)$', line)
        if m:
            for i in d_ids_of(m.group(1)):
                if i not in ids:
                    ids.append(i)
    return ids


def evidence_of(text):
    """체크 줄에서 번호와 '근거' 라벨을 뺀 나머지. 비어 있으면 근거를 안 적은 것."""
    t = text.lstrip('*_` ')
    t = re.sub(r'^(?:D\d+[\s,·/]*)+', '', t)
    t = re.sub(r'근거\s*[:：]?', '', t)
    return t.strip(' \t—–-:*_`.')


def git_out(cwd, *args):
    try:
        r = subprocess.run(['git', '-c', 'core.quotepath=false', '-C', cwd] + list(args),
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def git_info(plans):
    """(폴더 → 마지막 커밋 날짜, 커밋 안 된 변경이 있는 폴더들). git 저장소가 아니면 ({}, set())."""
    dates, dirty = {}, set()
    log = git_out(plans, 'log', '--format=@@%cs', '--name-only', '--relative', '--', '.')
    if log is None:
        return dates, dirty
    day = None
    for line in log.splitlines():
        if line.startswith('@@'):
            day = line[2:]
        elif line.strip() and day:
            dates.setdefault(nfc(line.strip().strip('"').split('/')[0]), day)
    prefix = (git_out(plans, 'rev-parse', '--show-prefix') or '').strip()
    for line in (git_out(plans, 'status', '--porcelain', '--', '.') or '').splitlines():
        path = line[3:].split(' -> ')[-1].strip().strip('"')
        if prefix and path.startswith(prefix):
            path = path[len(prefix):]
        if path:
            dirty.add(nfc(path.split('/')[0]))
    return dates, dirty


def newest_mtime(folder):
    best = 0.0
    for dirpath, _dirs, files in os.walk(folder):
        for f in files:
            try:
                best = max(best, os.path.getmtime(os.path.join(dirpath, f)))
            except OSError:
                pass
    return datetime.date.fromtimestamp(best).isoformat() if best else None


def analyze(folder, dates=None, dirty=None):
    """계획 폴더 하나를 읽어 dict 로. 파일을 쓰지 않는다."""
    slug = nfc(os.path.basename(os.path.normpath(folder)))
    names = {nfc(n): n for n in sorted(os.listdir(folder))
             if n.endswith('.md') and os.path.isfile(os.path.join(folder, n))}
    checklist = next((n for n in CHECKLIST_NAMES if n in names), None)
    spec = next((n for n in SPEC_NAMES if n in names), None)
    texts = {n: read_text(os.path.join(folder, names[n])) for n in names}

    counted = [checklist] if checklist else sorted(names)
    sections = []
    for n in counted:
        for s in parse_sections(texts[n]):
            s['file'] = n
            s['kind'] = section_kind(s['title']) if checklist else 'todo'
            s['checked'] = sum(1 for i in s['items'] if i['checked'])
            s['total'] = len(s['items'])
            sections.append(s)

    status, started = (None, None)
    for n in ([checklist] if checklist else []) + [n for n in sorted(names) if n != checklist]:
        status, started = parse_status(texts[n])
        if status:
            break

    total = sum(s['total'] for s in sections)
    checked = sum(s['checked'] for s in sections)
    human = [s for s in sections if s['kind'] == 'human']
    human_left = sum(s['total'] - s['checked'] for s in human)
    ai_left = (total - checked) - human_left
    now = next(([l for l in s['lines'] if l.strip()] for s in sections if s['kind'] == 'now'), [])
    guides = sum(len(GUIDE_RE.findall(t)) for t in texts.values())
    # 본문에서 `[미정]` 이라는 표기를 설명하느라 적은 것(코드 표기 안)은 세지 않는다
    plain = INLINE_CODE_RE.sub('', '\n'.join('\n'.join(body_lines(t)) for t in texts.values()))
    undecided = plain.count('[미정]') + len(re.findall(r'\bTBD\b', plain))

    # 완료 조건 대조 — spec.md 에 D 번호가 있을 때만
    conditions, warnings = [], []
    spec_ids = spec_d_ids(texts[spec]) if spec == 'spec.md' else []
    seen = {}
    for s in sections:
        if s['kind'] not in ('verify', 'human'):
            continue
        for item in s['items']:
            for i in d_ids_of(item['text']):
                seen.setdefault(i, {'checked': item['checked'], 'kind': s['kind'], 'text': item['text']})
    for i in spec_ids:
        hit = seen.get(i)
        conditions.append({'id': i, 'state': ('없음' if not hit else '확인됨' if hit['checked']
                                              else '사람 확인 대기' if hit['kind'] == 'human' else '남음'),
                           'text': hit['text'] if hit else ''})
    missing = [i for i in spec_ids if i not in seen]
    extra = [i for i in seen if i not in spec_ids] if spec_ids else []
    no_evidence = [i for i, hit in seen.items()
                   if hit['checked'] and hit['kind'] == 'verify' and not evidence_of(hit['text'])]

    left = total - checked
    if status == '완료' and left:
        warnings.append('상태는 완료인데 체크 안 된 항목이 %d개 남아 있음' % left)
    if status in ('초안', '진행 중') and total and not left:
        warnings.append("다 체크됐는데 상태가 '%s' 임 — 확인 대기로 옮기거나 마감할 때" % status)
    if status in ('초안', '진행 중') and total and left and not ai_left:
        warnings.append('AI 몫은 끝났고 사람 확인 %d개만 남음 — 상태를 확인 대기로 옮길 때' % human_left)
    if missing:
        warnings.append('spec.md 의 %s 을(를) checklist.md 가 받지 않음' % ', '.join(missing))
    if extra:
        warnings.append('checklist.md 의 %s 이(가) spec.md 완료 조건에 없음' % ', '.join(extra))
    if no_evidence:
        warnings.append('%s 이(가) 체크됐는데 근거가 비어 있음' % ', '.join(no_evidence))
    if guides:
        warnings.append('안내 주석이 %d개 남아 있음 (템플릿을 덜 채움)' % guides)
    if undecided and status in OPEN:
        warnings.append('[미정]·TBD 가 %d곳 남아 있음' % undecided)
    if status in CLOSED:
        close = next((s for s in sections if s['kind'] == 'close'), None)
        result = next((l for l in (close['lines'] if close else []) if re.match(r'\s*-\s*결과\s*[:：]', l)), None)
        if result is not None and not re.sub(r'\s*-\s*결과\s*[:：]', '', result).strip():
            warnings.append('마감 절의 결과가 비어 있음')

    if status in CLOSED or (status is None and total and not left):
        group = 'closed'
    elif status is None and not total:
        group = 'empty'       # 체크박스도 상태도 없는 폴더 (설계 문서 한 장 등)
    else:
        group = 'open'

    is_dirty = slug in (dirty or set())
    changed = None if is_dirty else (dates or {}).get(slug)
    if not changed:
        changed = newest_mtime(folder)
    return {
        'slug': slug, 'path': folder, 'status': status or NO_STATUS, 'started': started, 'group': group,
        'checked': checked, 'total': total, 'human_left': human_left,
        'last_changed': changed, 'uncommitted': is_dirty,
        'files': sorted(names), 'now': now, 'conditions': conditions, 'warnings': warnings,
        'sections': [{'title': s['title'], 'kind': s['kind'], 'file': s['file'], 'checked': s['checked'],
                      'total': s['total'],
                      'left': [i['text'] for i in s['items'] if not i['checked']]} for s in sections],
    }


def find_root(arg):
    if arg:
        return os.path.abspath(arg)
    top = git_out(os.getcwd(), 'rev-parse', '--show-toplevel')
    return top.strip() if top and top.strip() else os.getcwd()


def plan_folders(plans):
    return [os.path.join(plans, n) for n in sorted(os.listdir(plans))
            if not n.startswith('.') and os.path.isdir(os.path.join(plans, n))]


def width(s):
    return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in s)


def pad(s, w):
    return s + ' ' * max(1, w - width(s))


def order_key(p):
    rank = OPEN.index(p['status']) if p['status'] in OPEN else (
        len(OPEN) + 2 + CLOSED.index(p['status']) if p['status'] in CLOSED else (
            len(OPEN) + 1 if p['status'] == NO_STATUS else len(OPEN)))
    day = p['last_changed'] or '0000-00-00'
    return (rank, [-ord(c) for c in day], p['slug'])


def cmd_list(args):
    plans = os.path.join(find_root(args.root), 'docs', 'plans')
    if not os.path.isdir(plans):
        print('docs/plans 가 없어: %s' % plans, file=sys.stderr)
        return 3
    dates, dirty = git_info(plans)
    items = sorted((analyze(f, dates, dirty) for f in plan_folders(plans)), key=order_key)
    shown = items if args.all else [p for p in items if p['group'] == 'open']
    if args.json:
        print(json.dumps({'plans_dir': plans, 'plans': shown}, ensure_ascii=False, indent=2))
        return 0
    n = {g: sum(1 for p in items if p['group'] == g) for g in ('open', 'closed', 'empty')}
    print(plans)
    print('열린 계획 %d개 · 끝난 계획 %d개 · 셀 것이 없는 폴더 %d개' % (n['open'], n['closed'], n['empty']))
    if not shown:
        print('\n보여줄 계획이 없어.' + ('' if args.all else ' 끝난 것까지 보려면 --all'))
        return 0
    rows = [('상태', '체크', '사람 확인', '마지막 변경', '계획')]
    for p in shown:
        rows.append((
            p['status'],
            '%d/%d' % (p['checked'], p['total']) if p['total'] else '-',
            '%d개 남음' % p['human_left'] if p['human_left'] else '-',
            (p['last_changed'] or '?') + (' *' if p['uncommitted'] else ''),
            p['slug'] + (' !' if p['warnings'] else ''),
        ))
    widths = [max(width(r[i]) for r in rows) + 2 for i in range(4)]
    print()
    for r in rows:
        print(''.join(pad(r[i], widths[i]) for i in range(4)) + r[4])
    if any(p['uncommitted'] for p in shown):
        print('\n* 커밋 안 된 변경이 있어서 파일 수정 시각으로 적음')
    flagged = [p for p in shown if p['warnings']]
    if flagged:
        print('\n눈여겨볼 것 (!)')
        for p in flagged:
            for w in p['warnings']:
                print('- %s: %s' % (p['slug'], w))
    return 0


def resolve_plan(args):
    plans = os.path.join(find_root(args.root), 'docs', 'plans')
    if os.path.isdir(args.slug) and os.path.abspath(args.slug) != os.path.abspath(plans):
        folder = os.path.abspath(args.slug)
        return folder, os.path.dirname(folder)
    name = os.path.basename(os.path.normpath(args.slug))
    if os.path.isdir(plans):
        for n in os.listdir(plans):
            if nfc(n) == nfc(name) and os.path.isdir(os.path.join(plans, n)):
                return os.path.join(plans, n), plans
    print('계획 폴더가 없어: %s' % os.path.join(plans, name), file=sys.stderr)
    if os.path.isdir(plans):
        near = difflib.get_close_matches(name, [nfc(os.path.basename(f)) for f in plan_folders(plans)], n=3)
        if near:
            print('비슷한 이름: %s' % ', '.join(near), file=sys.stderr)
    return None, plans


def cmd_status(args):
    folder, plans = resolve_plan(args)
    if not folder:
        return 3
    dates, dirty = git_info(plans)
    p = analyze(folder, dates, dirty)
    if args.json:
        print(json.dumps(p, ensure_ascii=False, indent=2))
        return 0
    head = '%s — %s' % (p['slug'], p['status'])
    extra = ['시작 %s' % p['started']] if p['started'] else []
    extra.append('마지막 변경 %s%s' % (p['last_changed'] or '?', ' (커밋 안 된 변경 있음)' if p['uncommitted'] else ''))
    print('%s (%s)' % (head, ', '.join(extra)))
    print('  %s' % p['path'])
    print('  파일: %s' % ', '.join(p['files']) if p['files'] else '  파일: 없음')
    if p['now']:
        print('\n지금 상태')
        for l in p['now']:
            print('  ' + l.rstrip())
    if p['sections']:
        print('\n체크')
        w = max(width(s['title']) for s in p['sections']) + 2
        for s in p['sections']:
            if s['total']:
                print('  ' + pad(s['title'], w) + '%d/%d' % (s['checked'], s['total']))
        print('  ' + pad('합계', w) + '%d/%d' % (p['checked'], p['total']))
    if p['conditions']:
        print('\n완료 조건 (spec.md)')
        for c in p['conditions']:
            print('  %-4s %s' % (c['id'], c['state']))
    left = [(s['title'], t) for s in p['sections'] for t in s['left']]
    if left:
        print('\n남은 항목 %d개' % len(left))
        for title, t in left[:args.limit]:
            print('  [%s] %s' % (title, t or '(빈 항목)'))
        if len(left) > args.limit:
            print('  … %d개 더 (--limit 으로 늘려)' % (len(left) - args.limit))
    if p['warnings']:
        print('\n눈여겨볼 것')
        for w in p['warnings']:
            print('- ' + w)
    return 0


def cmd_new(args):
    slug = args.slug
    if not SLUG_RE.match(slug) or len(slug) > 60:
        print('slug 는 영문 소문자·숫자를 하이픈으로 이은 이름이어야 해 (예: chat-panel-ai-bridge): %r' % slug,
              file=sys.stderr)
        return 2
    if slug in VAGUE_SLUGS:
        print("'%s' 만으로는 무슨 작업인지 알 수 없어. 주제가 드러나게 지어 (예: %s-login-timeout)" % (slug, slug),
              file=sys.stderr)
        return 2
    try:
        day = datetime.date.fromisoformat(args.date).isoformat() if args.date else datetime.date.today().isoformat()
    except ValueError:
        print('--date 는 YYYY-MM-DD 형식이어야 해: %r' % args.date, file=sys.stderr)
        return 2
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'templates')
    sources = [os.path.join(tdir, n) for n in TEMPLATE_NAMES]
    if not all(os.path.isfile(s) for s in sources):
        print('템플릿이 없어: %s' % tdir, file=sys.stderr)
        return 4
    folder = os.path.join(find_root(args.root), 'docs', 'plans', slug)
    if os.path.lexists(folder) and (not os.path.isdir(folder) or os.listdir(folder)):
        print('이미 있어서 건드리지 않았어: %s' % folder, file=sys.stderr)
        print('이어서 쓸 거면 그 파일을 직접 고치고, 다른 작업이면 다른 slug 를 써.', file=sys.stderr)
        return 3
    os.makedirs(folder, exist_ok=True)
    for name, src in zip(TEMPLATE_NAMES, sources):
        text = read_text(src).replace('{{slug}}', slug).replace('{{today}}', day)
        with open(os.path.join(folder, name), 'x', encoding='utf-8') as f:   # 'x' — 있으면 실패한다
            f.write(text)
    print('만들었어: %s' % folder)
    for name in TEMPLATE_NAMES:
        print('  ' + name)
    print('안내 주석(<!-- 안내: … -->)을 내용으로 바꿔 채워. 다 채우면 `plans.py status %s` 로 확인해.' % slug)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog='plans.py', description='docs/plans 의 계획 폴더를 세고, 새 폴더의 뼈대를 만든다.')
    sub = ap.add_subparsers(dest='cmd')
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--root', help='프로젝트 루트 (기본: 지금 폴더가 속한 git 저장소의 최상위, 없으면 지금 폴더)')

    p = sub.add_parser('list', parents=[common], help='열린 계획을 표로 (읽기만)')
    p.add_argument('--all', action='store_true', help='끝난 계획과 셀 것이 없는 폴더까지')
    p.add_argument('--json', action='store_true')
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser('status', parents=[common], help='계획 하나를 자세히 (읽기만)')
    p.add_argument('slug', help='계획 이름이나 폴더 경로')
    p.add_argument('--limit', type=int, default=20, help='남은 항목을 몇 개까지 보여줄지 (기본 20)')
    p.add_argument('--json', action='store_true')
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser('new', parents=[common], help='세 파일의 뼈대를 만든다 (있는 폴더는 건드리지 않음)')
    p.add_argument('slug', help='영문 kebab-case 이름')
    p.add_argument('--date', help='시작일 YYYY-MM-DD (기본: 오늘)')
    p.set_defaults(fn=cmd_new)

    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help()
        return 2
    return args.fn(args)


if __name__ == '__main__':
    sys.exit(main())
