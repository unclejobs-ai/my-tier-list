#!/usr/bin/env python3
"""Build index.html from lists.json and the skill's template and icons. Standard library only.

python3 build.py          write index.html
python3 build.py --check  fail if index.html is out of date
"""
import base64
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'index.html'
ASSETS = ROOT / 'skills' / 'tier-list' / 'assets'


def render():
    data = json.loads((ROOT / 'lists.json').read_text(encoding='utf-8'))
    icons = {}
    for key, name in json.loads((ASSETS / 'icons.json').read_text(encoding='utf-8')).items():
        raw = (ASSETS / 'icons' / f'{key}.webp').read_bytes()
        icons[key] = [name, 'data:image/webp;base64,' + base64.b64encode(raw).decode()]
    for one in data['lists']:
        ids = [item['id'] for item in one['items']]
        if len(ids) != len(set(ids)):
            sys.exit(f"{one['name']}: two items share an id")
        for item in one['items']:
            if item['id'] not in icons:
                sys.exit(f"{one['name']}: no icon for {item['id']}")
            item.setdefault('where', '')
    text = json.dumps({'lists': data['lists'], 'icons': icons}, ensure_ascii=False, separators=(',', ':'))
    return (ASSETS / 'template.html').read_text(encoding='utf-8').replace('__DATA__', text.replace('</', '<\\/'))


html = render()
if '--check' in sys.argv:
    if not OUT.exists() or OUT.read_text(encoding='utf-8') != html:
        sys.exit('index.html is out of date. Run python3 build.py')
    print('index.html is up to date')
else:
    OUT.write_text(html, encoding='utf-8')
    print(f'index.html: {len(html.encode()) // 1024} KB')
