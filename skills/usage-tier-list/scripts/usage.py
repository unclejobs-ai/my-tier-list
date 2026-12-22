#!/usr/bin/env python3
"""Rank the tools someone really uses, from records already on their computer.

  usage.py collect [-o usage.json]            read the records (use -o - to print them)
  usage.py show usage.json [more.json ...]    print the ranking as a table
  usage.py make usage.json [more.json ...]    draw the tier lists
        [--views map,overall,heat,category] [--lang en|ko] [--exclude "Name,Name"] [--handle @you] [-o FOLDER]

Records are read locally and never sent. Drawing downloads logos that are not on this computer. Shell history is read only to count program names: full commands, arguments,
paths and unknown words are never stored or printed. Standard library only.
"""
import argparse
import collections
import datetime as dt
import json
import os
import pathlib
import plistlib
import re
import shlex
import shutil
import sqlite3
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve()
HOME = pathlib.Path.home()
DAY = 86400
APPLE = 978307200  # seconds from 1970 to 2001, where Apple's clock starts
PRIVATE = {'finance', 'medical', 'healthcare-fitness', 'lifestyle', 'social-networking-dating'}
SYSTEM_DIRS = ('/bin/', '/sbin/', '/usr/bin/', '/usr/sbin/', '/usr/libexec/')
WRAPPERS = {'sudo', 'env', 'command', 'exec', 'nohup', 'time', 'caffeinate', 'noglob', 'builtin'}


def catalog():
    return json.loads((HERE.parent.parent / 'assets' / 'catalog.json').read_text(encoding='utf-8'))


# ---------- collect ----------

def shell_events(notes):
    """(time, command line) from zsh, bash, fish and Atuin. Stays inside this process."""
    seen, out, undated = set(), [], 0

    def add(when, line):
        key = (int(when), line)
        if key not in seen:
            seen.add(key)
            out.append(key)

    hist = pathlib.Path(os.environ.get('HISTFILE') or HOME / '.zsh_history')
    for path in {hist, HOME / '.zsh_history'}:
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        # zsh stores some bytes as 0x83 followed by the byte xor 32.
        raw = re.sub(rb'\x83(.)', lambda m: bytes([m[1][0] ^ 32]), raw, flags=re.S)
        text = raw.decode('utf-8', 'replace')
        for m in re.finditer(r'^: (\d{9,11}):\d+;(.*)$', text, re.M):
            add(m[1], m[2])
        undated += sum(1 for line in text.splitlines() if line and not line.startswith(': '))
    try:
        when = None
        for line in (HOME / '.bash_history').read_text(errors='replace').splitlines():
            if re.fullmatch(r'#\d{9,11}', line):
                when = line[1:]
            elif when:
                add(when, line)
                when = None
    except OSError:
        pass
    try:
        text = (HOME / '.local/share/fish/fish_history').read_text(errors='replace')
        for m in re.finditer(r'^- cmd: (.*)\n\s+when: (\d+)', text, re.M):
            add(m[2], m[1])
    except OSError:
        pass
    for db in {HOME / '.atuin/data/history.db', HOME / '.local/share/atuin/history.db'}:
        try:
            with sqlite3.connect(f'file:{db}?mode=ro', uri=True) as q:
                for when, line in q.execute('select timestamp/1000000000, command from history where deleted_at is null'):
                    add(when, line)
        except sqlite3.Error:
            pass
    if not out:
        notes.append('No shell history with times was found, so command line tools have no record.')
    return out


BUILTINS = set('alias bg bind break case cd clear command continue declare dirs disown do done echo elif else enable esac eval exec exit export false fc fg fi for function hash help history if jobs let local logout popd printf pushd pwd read return select set shift source suspend test then time times trap true type typeset ulimit umask unalias unset until wait while'.split())


def system_command(word):
    return word in BUILTINS or any(os.path.exists(d + word) for d in SYSTEM_DIRS)


def aliases():
    found = {}
    for name in ['.zshrc', '.bashrc', '.bash_profile', '.zsh_aliases', '.aliases', '.config/fish/config.fish']:
        try:
            text = (HOME / name).read_text(errors='replace')
        except OSError:
            continue
        for m in re.finditer(r'''^\s*alias\s+([\w.-]+)[= ](['"]?)([\w./-]+)''', text, re.M):
            found[m[1]] = os.path.basename(m[3])
    return found


def programs(line):
    """Program names a command line starts. Never returns arguments."""
    names = []
    for part in re.split(r'\|\||&&|[|;&]', line)[:6]:
        try:
            words = shlex.split(part, comments=True)
        except ValueError:
            words = part.split()
        while words and (words[0] in WRAPPERS or re.fullmatch(r'\w+=.*', words[0], re.S)):
            words.pop(0)
        if words:
            names.append(os.path.basename(words[0]))
    return names


def collect_commands(cat, now, notes, apps):
    alias, where, tools = aliases(), {}, {}
    # `kaku` in a terminal and Kaku.app are one tool.
    # Echo.app and the shell's `echo` are not, so names of system commands never match an app.
    known = {n.casefold(): n for n in [*cat['tools'], *apps] if ' ' not in n and not system_command(n.casefold())} | cat['commands']

    def tool_name(word):
        word = alias.get(word, word)
        if word in known:
            return known[word]
        if not re.fullmatch(r'[a-z][a-z0-9._+-]{1,23}', word):
            return None
        if word not in where:
            path = shutil.which(word) or ''
            # A program someone installed counts. Built-ins, system tools and anything unknown do not.
            where[word] = bool(path) and not system_command(word)
        return word if where[word] else None

    for when, line in shell_events(notes):
        for name in {tool_name(w) for w in programs(line)}:
            if name is None or when > now or when < now - 730 * DAY:
                continue
            tools.setdefault(name, collections.Counter())[dt.date.fromtimestamp(when).isoformat()] += 1
    return tools


def bundle_info(app):
    try:
        with open(app / 'Contents/Info.plist', 'rb') as f:
            return plistlib.load(f)
    except (OSError, ValueError, plistlib.InvalidFileException):
        return {}


def when_iso(value):
    m = re.match(r'(\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d) \+0000', value or '')
    if not m:
        return None
    return dt.datetime(*map(int, m.groups()), tzinfo=dt.timezone.utc).timestamp()


def screen_time(notes):
    """Hours in front per bundle id, when this process is allowed to read Apple's database."""
    db = HOME / 'Library/Application Support/Knowledge/knowledgeC.db'
    out = {}
    try:
        with sqlite3.connect(f'file:{db}?mode=ro', uri=True) as q:
            for bundle, start, end in q.execute("select ZVALUESTRING, ZSTARTDATE, ZENDDATE from ZOBJECT where ZSTREAMNAME = '/app/usage'"):
                if bundle and end > start:
                    day = dt.date.fromtimestamp(start + APPLE).isoformat()
                    out.setdefault(bundle, collections.Counter())[day] += (end - start) / 3600
    except sqlite3.Error:
        notes.append('Screen time could not be read. That is fine: launch counts are used. (Reading it needs Full Disk Access for the terminal.)')
    return out


def collect_apps(cat, now, notes):
    if sys.platform != 'darwin':
        notes.append('App records are only read on a Mac. This list covers command line tools.')
        return {}
    paths = []
    for root in ['/Applications', '/Applications/Utilities', str(HOME / 'Applications'), '/System/Applications', '/System/Applications/Utilities']:
        paths += sorted(pathlib.Path(root).glob('*.app'))
    minutes, apps, cleared = screen_time(notes), {}, []
    keys = ['kMDItemUseCount', 'kMDItemLastUsedDate', 'kMDItemDateAdded', 'kMDItemUsedDates']
    for path in paths:
        name = path.stem
        if name in cat['system'] or name in apps:
            continue
        info = bundle_info(path)
        res = subprocess.run(['mdls', '-plist', '-', *[a for k in keys for a in ('-name', k)], str(path)], capture_output=True, timeout=30)
        try:
            meta = plistlib.loads(res.stdout)
        except (ValueError, plistlib.InvalidFileException):
            meta = {}
        stamp = {k: (v.replace(tzinfo=dt.timezone.utc).timestamp() if isinstance(v, dt.datetime) else None) for k, v in meta.items()}
        count = meta.get('kMDItemUseCount')
        bundle = info.get('CFBundleIdentifier', '')
        hours = minutes.get(bundle, {})
        if str(path).startswith('/System') and not count and not hours:
            continue
        # An update can replace the app and its dates. Its own data folder is often older.
        first = [stamp.get('kMDItemDateAdded')]
        for folder in [HOME / 'Library/Application Support' / name, HOME / 'Library/Containers' / bundle, HOME / 'Library/Application Support' / bundle]:
            try:
                if bundle and folder.exists():
                    first.append(folder.stat().st_birthtime)
            except (OSError, AttributeError):
                pass
        first = [x for x in first if x]
        days = sorted({dt.date.fromtimestamp(d.replace(tzinfo=dt.timezone.utc).timestamp()).isoformat() for d in meta.get('kMDItemUsedDates') or [] if isinstance(d, dt.datetime)} | set(hours))
        category = str(info.get('LSApplicationCategoryType', '')).removeprefix('public.app-category.')
        apps[name] = dict(path=str(path), count=count, last=stamp.get('kMDItemLastUsedDate'), first=min(first) if first else None,
                          hours=round(sum(hours.values()), 2) or None, days=days, private=category in PRIVATE)
        if not count and not hours:
            cleared.append(name)
    return apps


def collect(cat):
    now, notes = dt.datetime.now().timestamp(), []
    tools = {}
    for name, a in collect_apps(cat, now, notes).items():
        last = a['last'] or (dt.datetime.fromisoformat(a['days'][-1]).timestamp() + DAY / 2 if a['days'] else None)
        tools[name] = dict(name=name, category=cat['tools'].get(name), app=a['path'], private=a['private'],
                           launches=a['count'], hours=a['hours'], last=last, first=a['first'])
    for name, days in collect_commands(cat, now, notes, tools).items():
        t = tools.setdefault(name, dict(name=name, category=cat['tools'].get(name)))
        t['runs'] = dict(sorted(days.items()))
    return dict(type='usage', version=1, at=now, notes=notes, tools=sorted(tools.values(), key=lambda t: t['name'].casefold()))


def carry_over(old, new):
    """macOS sometimes clears an app's count when it updates. Keep what an earlier file already knew."""
    before = {t['name']: t for t in old['tools']}
    for t in new['tools']:
        o = before.get(t['name'])
        if not o:
            continue
        t['category'] = o.get('category') or t.get('category')
        # `raw` is what macOS says now, `base` what it had counted before each reset.
        raw, was, base = t.get('launches') or 0, o.get('raw', o.get('launches')) or 0, o.get('base') or 0
        base += was if raw < was else 0
        t.update(raw=raw, base=base, launches=(base + raw) or None)
        week_ago = dt.date.fromtimestamp(new['at'] - 14 * DAY).isoformat()
        if t['launches'] and not t.get('app') and not any(d >= week_ago for d in t.get('runs') or {}):
            t['gone'] = True
        t['icon'] = o.get('icon')
        for key, pick in (('last', max), ('first', min)):
            have = [x for x in (o.get(key), t.get(key)) if x]
            t[key] = pick(have) if have else None
        if o.get('hidden'):
            t['hidden'] = True
    now = {t['name'] for t in new['tools']}
    # Deleted apps disappear from macOS. Remember them, so a later list can show what was left behind.
    new['tools'] += [dict(o, gone=True) for o in old['tools'] if o['name'] not in now and (o.get('launches') or o.get('runs') or o.get('hours'))]


# ---------- rank ----------

def merge(files):
    tools = {}
    for data in files:
        for t in data['tools']:
            m = tools.setdefault(t['name'], dict(name=t['name'], category=None, app=None, private=False, hidden=False, gone=True, launches=0, hours=0, last=None, first=None, runs=collections.Counter()))
            m['category'] = m['category'] or t.get('category')
            m['icon'] = m.get('icon') or t.get('icon')
            if t.get('app') and (not m['app'] or not os.path.exists(m['app'])):
                m['app'] = t['app']
            m['gone'] &= bool(t.get('gone'))
            m['private'] |= bool(t.get('private'))
            m['hidden'] |= bool(t.get('hidden'))
            m['launches'] += t.get('launches') or 0
            m['hours'] += t.get('hours') or 0
            m['runs'].update(t.get('runs') or {})
            m['last'] = max([x for x in (m['last'], t.get('last')) if x], default=None)
            m['first'] = min([x for x in (m['first'], t.get('first')) if x], default=None)
    return tools


def age(day, now):
    return max(0, (now - dt.datetime.fromisoformat(day).timestamp()) / DAY)


def rank(tools, now):
    """Score launches, screen hours and command runs separately, then take each tool's best standing."""
    boards = {'launches': {}, 'hours': {}, 'runs': {}}
    for n, t in tools.items():
        runs = t['runs']
        if runs:
            t['last'] = max(t['last'] or 0, max(dt.datetime.fromisoformat(d).timestamp() + DAY / 2 for d in runs))
            first = min(dt.datetime.fromisoformat(d).timestamp() for d in runs)
            t['first'] = min(t['first'] or first, first)
        quiet = (now - t['last']) / DAY if t['last'] else 999
        fresh = 1 if quiet <= 4 else 0.7 if quiet <= 8 else 0.4 if quiet <= 15 else 0.15 if quiet <= 31 else 0.05
        if runs:
            # Recent runs weigh most: half after 30 days.
            boards['runs'][n] = sum(c * 0.5 ** (age(d, now) / 30) for d, c in runs.items()) * (1 if quiet <= 15 else 0.5 if quiet <= 31 else 0.15)
        if t['launches']:
            # Per day since it arrived, so an old app does not win only by age.
            owned = min(60, max(5, (now - (t['first'] or now - 60 * DAY)) / DAY))
            boards['launches'][n] = t['launches'] / owned * fresh
        if t['hours']:
            boards['hours'][n] = t['hours'] * fresh
        t['quiet'] = quiet
        t['total'] = t['launches'] + sum(runs.values())
        t['score'] = 0
    for kind, board in boards.items():
        order = sorted(board, key=board.get, reverse=True)
        for i, n in enumerate(order):
            t = tools[n]
            standing = 1 - i / max(len(order), 12)
            if kind == 'runs':  # few people type much, so a high place also needs enough runs
                standing = min(standing, 0.93 if board[n] < 20 else 1, 0.8 if board[n] < 5 else 1, 0.6 if board[n] < 2 else 1)
            if kind == 'hours' and board[n] < 5:
                standing = min(standing, 0.8)
            if t['total'] < 3 and t['hours'] < 0.5:
                standing = min(standing, 0.3)
            t['score'] = max(t['score'], standing)
    for t in tools.values():
        t['flow'] = flow(t, now)


def ranked(tools):
    """Visible tools, best first, each with a tier: about 10, 20, 30 and 40 percent, at most 10 to 14 a row."""
    order = sorted((t for t in tools.values() if t['score'] and not t['hidden'] and not t['gone']), key=lambda t: (-t['score'], -t['total'], t['name'].casefold()))
    n, sizes = len(order), []
    for share, most in ((0.1, 10), (0.2, 12), (0.3, 14), (0.4, 14)):
        sizes.append(min(most, max(1, round(n * share))))
    edges = [sum(sizes[:i + 1]) for i in range(4)]
    for i, t in enumerate(order):
        t['tier'] = next((l for l, e in zip('SABC', edges) if i < e), '')
    return order


def flow(t, now):
    """settled, rising, cooling or left. None when the record is too thin to say."""
    runs, owned = t['runs'], (now - t['first']) / DAY if t['first'] else 999
    if not t['total'] and not t['hours']:
        return None
    if t['gone']:
        return 'left' if t['total'] >= 8 else None
    if sum(runs.values()) >= max(5, t['launches']):
        recent = sum(c for d, c in runs.items() if age(d, now) <= 30)
        before = sum(c for d, c in runs.items() if 30 < age(d, now) <= 90) / 2
        if not recent and t['quiet'] > 30:
            return 'left' if t['total'] >= 8 else None
        if recent >= 4 and recent >= 1.6 * before and t['quiet'] <= 10:
            return 'rising'
        if before >= 3 and recent <= 0.5 * before:
            return 'cooling'
        return 'settled' if recent >= 4 else None
    if t['quiet'] > 30:
        return 'left' if t['total'] >= 8 else None
    if t['quiet'] > 7:
        return 'cooling' if t['total'] >= 10 else None
    if t['total'] < 10 and t['hours'] < 1:
        return None
    return 'rising' if owned <= 21 else 'settled'


def heat(shown, past, everything=False):
    """Hot: most used right now and not fading. Warm: still in use. Cool: used less lately. Cold: dropped or deleted."""
    going = [t for t in shown if t['flow'] in ('rising', 'settled')]
    by_total = lambda t: -t['total']  # noqa: E731
    top = 10 if len(going) > 16 else max(1, round(len(going) / 2))
    most = 999 if everything else 10
    return dict(hot=going[:top], warm=going[top:top + most], cool=sorted((t for t in shown if t['flow'] == 'cooling'), key=by_total)[:most],
                cold=sorted((t for t in [*shown, *past] if t['flow'] == 'left'), key=by_total)[:most])


def size(tools, now):
    """How much each tool was used per day while in use, so a dropped favorite keeps its size.

    App launches, screen hours and command runs are different units. Each is scaled to its own top tool.
    """
    rates = {'launches': {}, 'hours': {}, 'runs': {}}
    for n, t in tools.items():
        end = t['last'] or now
        if t['launches']:
            rates['launches'][n] = t['launches'] / min(120, max(7, (end - (t['first'] or end - 60 * DAY)) / DAY))
        if t['hours']:
            rates['hours'][n] = t['hours'] * (1 if t['hours'] >= 5 else 0.1)
        if t['runs']:
            final = max(dt.datetime.fromisoformat(d).timestamp() for d in t['runs'])
            rates['runs'][n] = sum(c for d, c in t['runs'].items() if final - dt.datetime.fromisoformat(d).timestamp() <= 60 * DAY) / 60
    for t in tools.values():
        t['size'] = 0
    for rate in rates.values():
        top = max(rate.values(), default=0)
        for n, v in rate.items():
            tools[n]['size'] = max(tools[n]['size'], v / top)


# ---------- draw ----------

WORDS = {
    'en': dict(map='My tool market', size='Size: share of use. Color: how I feel now.', foot='My own usage records, {}. Apps and commands are scaled separately. Cold tools keep their old size.', overall='What I really use', category='My tools by category', heat='My tools, hot to cold', last='last used {}', never='no record',
               uses='{} uses', runs='{} runs', hours='{} h on screen', caption=['Most used', 'Often', 'Regularly', 'Sometimes'],
               hot=('Hot', 'Obsessed'), warm=('Warm', 'Still love it'), cool=('Cool', 'Drifting apart'), cold=('Cold', 'On a break'),
               note='Ranked from my own usage records on {}. Relative to my other tools, not a review of them.'),
    'ko': dict(map='내 도구 시가총액', size='크기: 사용 점유율, 색: 지금 애정도', foot='내 사용 기록, {}. 앱과 명령어는 따로 맞췄고, 떠난 도구는 쓰던 때 크기예요.', overall='내가 진짜 쓰는 도구', category='분야별 내 도구', heat='내 도구 애정도', last='마지막 사용 {}', never='기록 없음',
               uses='{}회 사용', runs='{}번 실행', hours='화면에 {}시간', caption=['제일 많이', '자주', '꾸준히', '가끔'],
               hot=('Hot', '푹 빠짐'), warm=('Warm', '여전히 좋음'), cool=('Cool', '멀어지는 중'), cold=('Cold', '잠시 쉬는 중'),
               note='{} 기준 내 사용 기록으로 매긴 순위예요. 내 도구끼리 비교한 것이고, 제품 평가는 아니에요.'),
}
COLORS = ['#ff7f78', '#ffb169', '#ffe07d', '#9be5b0', '#92c4ff', '#c6a4ff', '#f4b4d6', '#a8e3e6', '#d9dbe3', '#c9e27a']


def reason(t, w):
    bits = []
    if t['launches']:
        bits.append(w['uses'].format(f"{t['launches']:,}"))
    if t['runs']:
        bits.append(w['runs'].format(f"{sum(t['runs'].values()):,}"))
    if t['hours'] >= 0.1:
        bits.append(w['hours'].format(round(t['hours'], 1)))
    if t['last']:
        bits.append(w['last'].format(dt.date.fromtimestamp(t['last']).isoformat()))
    return ', '.join(bits) or w['never']


def specs(tools, cat, now, lang, views):
    w, out = WORDS[lang], {}
    note = w['note'].format(dt.date.fromtimestamp(now).isoformat())
    shown = ranked(tools)
    past = [t for t in tools.values() if t['gone'] and not t['hidden']]

    def item(t, tier):
        one = dict(name=cat['names'].get(t['name'], t['name']), tier=tier, note=reason(t, w))
        if t.get('icon'):
            one['icon'] = t['icon']
        elif t['app'] and os.path.exists(t['app']):
            one['icon'] = os.path.realpath(t['app'])
        elif t['name'] in cat['icons']:
            one['icon'] = cat['icons'][t['name']]
        return one

    if 'overall' in views:
        items = [item(t, t['tier']) for t in shown if t['tier']]
        tiers = [dict(label=l, caption=c, color=k) for l, c, k in zip('SABC', w['caption'], COLORS)]
        out['overall'] = dict(name=w['overall'], title=w['overall'], note=note, tiers=tiers, items=items)
    if 'category' in views:
        groups = {}
        for t in shown:
            if t['score'] > 0.55 and t['category']:
                groups.setdefault(t['category'], []).append(t)
        names = {k: v[lang] for k, v in cat['categories'].items()}
        order = sorted((g for g in groups if len(groups[g]) > 1), key=lambda g: -sum(t['score'] ** 3 for t in groups[g][:6]))
        tiers = [dict(label=names.get(g, g)[:20], color=COLORS[i % len(COLORS)]) for i, g in enumerate(order[:10])]
        items = [item(t, names.get(g, g)[:20]) for g in order[:10] for t in groups[g][:7]]
        out['category'] = dict(name=w['category'], title=w['category'], note=note, tiers=tiers, items=items)
    if 'heat' in views:
        rows = heat(shown, past)
        tiers = [dict(label=w[h][0], caption=w[h][1], color=c) for h, c in (('hot', '#ff7f78'), ('warm', '#ffb169'), ('cool', '#a8e3e6'), ('cold', '#92c4ff'))]
        items = [item(t, w[h][0]) for h in rows for t in rows[h]]
        out['heat'] = dict(name=w['heat'], title=w['heat'], note=note, tiers=tiers, items=items)
    return {k: v for k, v in out.items() if v['items']}


def market(tools, cat, now, lang, handle):
    """Data for the map: tools grouped by category, sized by use, colored by heat."""
    w, shown = WORDS[lang], ranked(tools)
    past = [t for t in tools.values() if t['gone'] and not t['hidden']]
    size(tools, now)
    rows = heat(shown, past, everything=True)
    feel = {t['name']: h for h in rows for t in rows[h]}
    for t in [*shown, *past]:  # too little to call a trend, so go by the last use
        if t['total'] >= 3 or t['hours'] >= 1:
            feel.setdefault(t['name'], 'warm' if t['quiet'] <= 15 else 'cool' if t['quiet'] <= 45 else 'cold')
    pool = sorted((t for t in [*shown, *past] if t['name'] in feel and t['category'] and t['size'] > 0), key=lambda t: -t['size'])[:60]
    total = sum(t['size'] for t in pool) or 1
    groups = {}
    for t in pool:
        icon = t.get('icon') or (os.path.realpath(t['app']) if t['app'] and os.path.exists(t['app']) else cat['icons'].get(t['name']))
        groups.setdefault(t['category'], []).append(dict(name=cat['names'].get(t['name'], t['name']), v=t['size'], share=100 * t['size'] / total, heat=feel[t['name']], note=reason(t, w), icon=icon))
    # Sectors too small to read share one.
    tiny = [g for g in groups if sum(i['share'] for i in groups[g]) < 2.5]
    if len(tiny) > 1:
        groups['other'] = sorted((i for g in tiny for i in groups.pop(g)), key=lambda i: -i['v'])
    order = sorted(groups, key=lambda g: -sum(i['v'] for i in groups[g]))
    colors = dict(hot='#d83a35', warm='#b9601a', cool='#2c7680', cold='#2d5fa8')
    return dict(title=w['map'], subtitle=w['size'], foot=w['foot'].format(dt.date.fromtimestamp(now).isoformat()), handle=handle,
                heat={h: dict(label=w[h][0], caption=w[h][1], color=c) for h, c in colors.items()},
                groups=[dict(name=cat['categories'].get(g, {}).get(lang, g), items=groups[g]) for g in order])


def draw_map(data, out, tool):
    sys.path.insert(0, str(tool.parent))
    import tier_list
    library = tier_list.library()
    names = {tier_list.norm(n): src for n, src in library.values()}
    for group in data['groups']:
        for i in group['items']:
            icon, i['icon'] = i['icon'], None
            try:
                i['icon'] = names.get(tier_list.norm(icon or i['name'])) or (tier_list.load_icon(icon, out) if icon else None)
            except Exception as e:  # noqa: BLE001 - a missing logo should not stop the map
                print(f"note: {i['name']}: icon not used ({e})")
    page = out / 'my-tools-map.html'
    text = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    page.write_text((HERE.parent.parent / 'assets/map.html').read_text(encoding='utf-8').replace('__DATA__', text), encoding='utf-8')
    print('page:', page.resolve())
    problem = tier_list.draw(page.resolve(), page.with_suffix('.png').resolve())
    print(f'no PNG: {problem}. Open the page and choose Download PNG.' if problem else f"image: {page.with_suffix('.png').resolve()}")
    return 3 if problem else 0


def engine():
    for path in [HERE.parent.parent.parent / 'tier-list/scripts/tier_list.py', *[HOME / d / 'tier-list/scripts/tier_list.py' for d in ('.agents/skills', '.claude/skills')]]:
        if path.exists():
            return path
    sys.exit('The tier-list skill is needed to draw. Install it: npx skills add unclejobs-ai/my-tier-list --skill tier-list')


def load(paths):
    files = []
    for p in paths:
        try:
            data = json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
        except (OSError, ValueError) as e:
            sys.exit(f'Cannot read {p}: {e}')
        if data.get('type') != 'usage':
            sys.exit(f'{p} is not a file made by "usage.py collect"')
        files.append(data)
    now = max(d['at'] for d in files)
    tools = merge(files)
    rank(tools, now)
    return tools, now


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='do', required=True)
    c = sub.add_parser('collect')
    c.add_argument('-o', '--out', default='usage.json')
    for name in ('show', 'make'):
        p = sub.add_parser(name)
        p.add_argument('files', nargs='+')
    p.add_argument('--views', default='map,overall,heat')
    p.add_argument('--lang', choices=['en', 'ko'], default='en')
    p.add_argument('--exclude', default='')
    p.add_argument('--include-private', action='store_true')
    p.add_argument('--handle', default='')
    p.add_argument('-o', '--out', default='.')
    a = ap.parse_args()
    cat = catalog()

    if a.do == 'collect':
        data = collect(cat)
        if a.out == '-':
            print(json.dumps(data, ensure_ascii=False))
            return
        path = pathlib.Path(a.out)
        if path.exists():
            carry_over(json.loads(path.read_text(encoding='utf-8')), data)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
        path.chmod(0o600)
        known = [t for t in data['tools'] if t.get('launches') or t.get('runs') or t.get('hours')]
        print(f"{len(known)} tools with a record, {len(data['tools']) - len(known)} without: {path.resolve()}")
        for n in data['notes']:
            print('note:', n)
        missing = [t['name'] for t in known if not t.get('category')]
        if missing:
            print('no category yet:', ', '.join(missing))
        private = [t['name'] for t in known if t.get('private')]
        if private:
            print('left out of images as private:', ', '.join(private))
        return

    tools, now = load(a.files)
    if a.do == 'show':
        for t in tools.values():
            t['tier'] = ''
        for t in [*ranked(tools), *(t for t in tools.values() if t['gone'])]:
            if t['score']:
                print(f"{t['tier'] or '-'}  {t['name'][:28]:28} {t['flow'] or '-':8} {t['category'] or '?':9} {reason(t, WORDS['en'])}{'  [private]' if t['private'] else ''}")
        return
    drop = {x.strip().casefold() for x in a.exclude.split(',') if x.strip()}
    unknown = drop - {n.casefold() for n in tools}
    if unknown:
        print('note: nothing is called', ', '.join(sorted(unknown)))
    for t in tools.values():
        t['hidden'] |= t['name'].casefold() in drop or (t['private'] and not a.include_private)
    views = [v.strip() for v in a.views.split(',')]
    if set(views) - {'map', 'overall', 'category', 'heat'}:
        ap.error('views are map, overall, heat and category')
    out, bad, tool = pathlib.Path(a.out), 0, engine()
    out.mkdir(parents=True, exist_ok=True)
    made = specs(tools, cat, now, a.lang, views)
    for view in views:
        if view == 'map':
            print('== map', flush=True)
            data = market(tools, cat, now, a.lang, a.handle)
            bad = max(bad, draw_map(data, out, tool)) if data['groups'] else bad
            continue
        if view not in made:
            print(f'{view}: not enough records')
            continue
        if a.handle:
            made[view]['handle'] = a.handle
        path = out / f'my-tools-{view}.json'
        path.write_text(json.dumps(made[view], ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'== {view}', flush=True)
        bad = max(bad, subprocess.run([sys.executable, str(tool), str(path)]).returncode)
    sys.exit(bad)


if __name__ == '__main__':
    main()
