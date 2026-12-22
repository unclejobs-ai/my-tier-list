#!/usr/bin/env python3
"""Turn a JSON spec into one tier list: an editable HTML page and a PNG.

  tier_list.py spec.json [-o OUT.html] [--no-png]
  tier_list.py --icons [WORD]     list the built-in icons

Standard library only. The PNG needs a Chromium browser (set TIER_LIST_BROWSER to choose one).
"""
import argparse
import base64
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request

ASSETS = pathlib.Path(__file__).resolve().parent.parent / 'assets'
TIERS = [('S', 'Essential', '#ff7f78'), ('A', 'Excellent', '#ffb169'), ('B', 'Good', '#ffe07d'),
         ('C', 'Okay', '#9be5b0'), ('D', 'Weak', '#92c4ff'), ('F', 'Avoid', '#c6a4ff')]
KOREAN = ['필수', '아주 좋음', '좋음', '보통', '아쉬움', '비추천']
COLORS = [c for _, _, c in TIERS] + ['#f5f5f7', '#9699a5']
MAX_IMAGE = 2_000_000
JXA = '''ObjC.import('AppKit');function run(a){const im=$.NSWorkspace.sharedWorkspace.iconForFile(a[0]);
const r=$.NSBitmapImageRep.alloc.initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(null,256,256,8,4,true,false,$.NSCalibratedRGBColorSpace,0,0);
$.NSGraphicsContext.saveGraphicsState;$.NSGraphicsContext.setCurrentContext($.NSGraphicsContext.graphicsContextWithBitmapImageRep(r));
im.drawInRectFromRectOperationFraction($.NSMakeRect(-24,-24,304,304),$.NSZeroRect,2,1);$.NSGraphicsContext.restoreGraphicsState;
r.representationUsingTypeProperties(4,$({})).writeToFileAtomically(a[1],true)}'''


def norm(text):
    return re.sub(r'[^\w+#]', '', text.casefold())


def sniff(raw, hint=''):
    if raw[:8] == b'\x89PNG\r\n\x1a\n':
        return 'image/png'
    if raw[:3] == b'\xff\xd8\xff':
        return 'image/jpeg'
    if raw[:4] == b'RIFF' and raw[8:12] == b'WEBP':
        return 'image/webp'
    if raw[:4] == b'GIF8':
        return 'image/gif'
    if b'<svg' in raw[:2000].lower():
        return 'image/svg+xml'
    raise ValueError(f'not a PNG, JPEG, WebP, GIF or SVG image {hint}'.strip())


def data_uri(raw, hint=''):
    if len(raw) > MAX_IMAGE:
        raise ValueError(f'image is larger than {MAX_IMAGE // 1_000_000} MB')
    return f'data:{sniff(raw, hint)};base64,' + base64.b64encode(raw).decode()


def load_icon(value, base):
    """An https address, a macOS .app, an image file or a data URI."""
    if value.startswith('data:'):
        head, _, body = value.partition(',')
        if not head.endswith(';base64'):
            raise ValueError('a data URI must be base64')
        return data_uri(base64.b64decode(body))
    if value.startswith('http://'):
        raise ValueError('use an https address')
    if value.startswith('https://'):
        req = urllib.request.Request(value, headers={'User-Agent': 'Mozilla/5.0 (tier-list skill)'})
        with urllib.request.urlopen(req, timeout=20) as res:
            if urllib.parse.urlsplit(res.url).scheme != 'https':
                raise ValueError('the address redirects away from https')
            return data_uri(res.read(MAX_IMAGE + 1))
    path = pathlib.Path(value).expanduser()
    path = path if path.is_absolute() else base / path
    if not path.exists():
        raise ValueError('no such file, address or built-in icon')
    if path.suffix == '.app':
        if sys.platform != 'darwin':
            raise ValueError('app icons can only be read on a Mac')
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / 'icon.png'
            subprocess.run(['osascript', '-l', 'JavaScript', '-e', JXA, str(path), str(out)], check=True, capture_output=True, timeout=30)
            return data_uri(out.read_bytes())
    return data_uri(path.read_bytes())


def library():
    names = json.loads((ASSETS / 'icons.json').read_text(encoding='utf-8'))
    return {k: [n, data_uri((ASSETS / 'icons' / f'{k}.webp').read_bytes())] for k, n in names.items()}


def build(spec, base):
    errors, warnings = [], []

    def text(obj, key, limit, where='', required=False):
        v = obj.get(key)
        if v is None or v == '':
            if required:
                errors.append(f'{where}{key} is missing')
            return ''
        if not isinstance(v, str):
            errors.append(f'{where}{key} must be text')
            return ''
        if len(v) > limit:
            errors.append(f'{where}{key} is longer than {limit} characters')
        return v.strip()

    if not isinstance(spec, dict):
        return None, ['the spec must be one JSON object'], []
    name = text(spec, 'name', 80, required=True)
    # A Korean topic gets a Korean heading and captions unless the spec sets its own.
    korean = bool(re.search('[가-힣]', name + str(spec.get('title') or '')))
    raw_tiers = spec.get('tiers') or [dict(label=a, caption=KOREAN[n] if korean else b, color=c) for n, (a, b, c) in enumerate(TIERS)]
    tiers, lookup = [], {}
    if not isinstance(raw_tiers, list) or len(raw_tiers) > 20:
        return None, ['tiers must be a list of up to 20 tiers'], []
    for n, t in enumerate(raw_tiers):
        t = {'label': t} if isinstance(t, str) else t
        if not isinstance(t, dict):
            errors.append(f'tier {n + 1} must be text or an object')
            continue
        label = text(t, 'label', 20, f'tier {n + 1}: ', True)
        color = t.get('color') or COLORS[n % len(COLORS)]
        if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
            errors.append(f'tier {label}: color must look like #ff7f78')
        one = dict(id=f't{n}', label=label, caption=text(t, 'caption', 40, f'tier {label}: '), color=color)
        for key in {label, t.get('id')} - {None, ''}:
            if norm(str(key)) in lookup and lookup[norm(str(key))] != one['id']:
                errors.append(f'two tiers are called {key}')
            lookup[norm(str(key))] = one['id']
        tiers.append(one)

    icons = library()
    by_name = {norm(n): k for k, (n, _) in icons.items()}
    items, used, seen = [], set(), set()
    raw_items = spec.get('items')
    if not isinstance(raw_items, list) or not raw_items or len(raw_items) > 500:
        return None, errors + ['items must be a list of 1 to 500 items'], []
    for n, i in enumerate(raw_items):
        i = {'name': i} if isinstance(i, str) else i
        if not isinstance(i, dict):
            errors.append(f'item {n + 1} must be text or an object')
            continue
        title = text(i, 'name', 200, f'item {n + 1}: ', True)
        if norm(title) in seen:
            errors.append(f'{title} is listed twice')
        seen.add(norm(title))
        tier = i.get('tier')
        if tier in (None, ''):
            tier_id = ''
        elif norm(str(tier)) in lookup:
            tier_id = lookup[norm(str(tier))]
        else:
            tier_id = ''
            errors.append(f'{title}: there is no tier called {tier}')
        icon = i.get('icon', i.get('image'))
        key, src = None, None
        if icon is None:
            key = by_name.get(norm(title))
        elif not isinstance(icon, str):
            errors.append(f'{title}: icon must be text')
        elif icon == 'none':
            pass
        elif icon.removeprefix('icon:') in icons:
            key = icon.removeprefix('icon:')
        elif norm(icon) in by_name:
            key = by_name[norm(icon)]
        else:
            try:
                src = load_icon(icon, base)
            except Exception as e:  # noqa: BLE001 - a missing picture should not stop the list
                warnings.append(f'{title}: icon not used ({e}), so it gets a letter tile')
        if key and key not in used:
            ident = key
        else:
            ident = f'item-{n}'
            if key:
                src = icons[key][1]
            if src:
                icons[ident] = [title, src]
        used.add(ident)
        if icon is None and key is None:
            warnings.append(f'{title}: no icon, so it gets a letter tile')
        items.append(dict(id=ident, name=title, tier=tier_id, why=text(i, 'note', 600, f'{title}: '), where=''))
    one = dict(id='list', name=name, title=text(spec, 'title', 120) or (f'{name} 티어 리스트' if korean else ''), unit='items', note=text(spec, 'note', 600), tiers=tiers, items=items)
    key = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:12]
    return dict(lists=[one], icons=icons, single=True, key=key, handle=text(spec, 'handle', 40)), errors, warnings


def browsers():
    if os.environ.get('TIER_LIST_BROWSER'):
        yield os.environ['TIER_LIST_BROWSER']
        return
    home = pathlib.Path.home()
    for pattern in ['Library/Caches/ms-playwright/chromium_headless_shell-*/*/*headless*shell', '.cache/ms-playwright/chromium_headless_shell-*/*/*headless*shell',
                    '.agent-browser/browsers/*/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', '.agent-browser/browsers/*/chrome']:
        yield from (str(p) for p in sorted(home.glob(pattern), reverse=True))
    for name in ['chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable', 'microsoft-edge', 'brave-browser']:
        if shutil.which(name):
            yield shutil.which(name)
    for app in ['Google Chrome', 'Chromium', 'Microsoft Edge', 'Brave Browser']:
        path = f'/Applications/{app}.app/Contents/MacOS/{app}'
        if os.path.exists(path):
            yield path


def draw(html, out):
    """Open the page headless in a throwaway profile and read back the image it draws."""
    last = 'no Chromium browser found'
    for browser in browsers():
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            cmd = [browser, '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--disable-extensions',
                   f'--user-data-dir={profile}', '--virtual-time-budget=15000', '--dump-dom', html.as_uri() + '#png']
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            except (OSError, subprocess.TimeoutExpired) as e:
                last = f'{pathlib.Path(browser).name}: {type(e).__name__}'
                continue
        found = re.search(r'<pre id="png">data:image/png;base64,([A-Za-z0-9+/=]+)</pre>', res.stdout)
        if found:
            out.write_bytes(base64.b64decode(found[1]))
            return None
        last = f'{pathlib.Path(browser).name} returned no image'
    return last


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec', nargs='?')
    ap.add_argument('-o', '--out')
    ap.add_argument('--no-png', action='store_true')
    ap.add_argument('--icons', nargs='?', const='', metavar='WORD')
    a = ap.parse_args()
    if a.icons is not None:
        names = json.loads((ASSETS / 'icons.json').read_text(encoding='utf-8'))
        print('\n'.join(n for n in sorted(names.values(), key=str.casefold) if a.icons.casefold() in n.casefold()) or 'No built-in icon matches.')
        return
    if not a.spec:
        ap.error('give a spec file, or --icons')
    path = pathlib.Path(a.spec).resolve()
    try:
        spec = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        sys.exit(f'Cannot read {path}: {e}')
    data, errors, warnings = build(spec, path.parent)
    if errors:
        sys.exit('Fix the spec:\n- ' + '\n- '.join(errors))
    out = pathlib.Path(a.out).resolve() if a.out else path.with_suffix('.html')
    text = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text((ASSETS / 'template.html').read_text(encoding='utf-8').replace('__DATA__', text), encoding='utf-8')
    for w in warnings:
        print('note:', w)
    items = data['lists'][0]['items']
    print(f"{len(items)} items, {sum(1 for i in items if not i['tier'])} unranked")
    print('page:', out)
    if not a.no_png:
        png = out.with_suffix('.png')
        problem = draw(out, png)
        if problem:
            print(f'no PNG: {problem}. Open the page and choose Export, then Download PNG.')
            sys.exit(3)
        print('image:', png)


if __name__ == '__main__':
    main()
