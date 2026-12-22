import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'skills/usage-tier-list/scripts'))
import usage  # noqa: E402

NOW = dt.datetime(2026, 6, 30, 12).timestamp()
DAY = usage.DAY


def tool(name, launches=0, last=0, first=100, runs=None, **more):
    return dict(name=name, category=more.pop('category', 'code'), launches=launches, last=NOW - last * DAY if launches else None,
                first=NOW - first * DAY if launches else None,
                runs={dt.date.fromtimestamp(NOW - d * DAY).isoformat(): c for d, c in (runs or {}).items()}, **more)


def ranked(*tools, now=NOW):
    out = usage.merge([dict(tools=list(tools))])
    usage.rank(out, now)
    return out


class Usage(unittest.TestCase):
    def test_history_never_leaves_more_than_program_names(self):
        secret = 'hunter2-s3cret'
        lines = [f'curl -H "Authorization: Bearer {secret}" https://internal.example', f'TOKEN={secret} gh auth login', f'{secret}', f'git commit -m "{secret}" && npm run {secret}',
                 f'echo {secret} | pbcopy', f'sudo -u me claude "{secret}"', f'./{secret}.sh']
        with tempfile.TemporaryDirectory() as tmp:
            home = pathlib.Path(tmp)
            (home / '.zsh_history').write_text(''.join(f': {int(NOW) - i}:0;{x}\n' for i, x in enumerate(lines)))
            with mock.patch.object(usage, 'HOME', home), mock.patch.dict(os.environ, {'HISTFILE': str(home / '.zsh_history')}), mock.patch.object(usage, 'collect_apps', return_value={}):
                data = usage.collect(usage.catalog())
        text = json.dumps(data)
        self.assertNotIn(secret, text)
        self.assertNotIn('internal.example', text)
        self.assertLessEqual({'GitHub CLI', 'Git', 'npm'}, {t['name'] for t in data['tools']})

    def test_shell_echo_is_not_the_echo_app(self):
        with mock.patch.object(usage, 'shell_events', return_value=[(int(NOW) - 5, 'echo hi'), (int(NOW) - 4, 'rex new')]), mock.patch.object(usage, 'aliases', return_value={}):
            found = usage.collect_commands(usage.catalog(), NOW, [], {'Echo': {}, 'Rex': {}})
        self.assertEqual(list(found), ['Rex'])

    def test_flow(self):
        t = ranked(tool('Old', 300, last=1), tool('New', 40, last=1, first=8), tool('Fading', 200, last=14), tool('Dropped', 90, last=50),
                   tool('Deleted', 500, last=2, gone=True), tool('Thin', 2, last=1),
                   tool('cli-up', runs={2: 9, 40: 2}), tool('cli-down', runs={20: 1, 40: 20}), tool('cli-left', runs={80: 20}))
        self.assertEqual({n: x['flow'] for n, x in t.items()}, {'Old': 'settled', 'New': 'rising', 'Fading': 'cooling', 'Dropped': 'left', 'Deleted': 'left', 'Thin': None,
                                                              'cli-up': 'rising', 'cli-down': 'cooling', 'cli-left': 'left'})

    def test_heat_rows(self):
        t = ranked(*[tool(f'T{i}', 300 - i * 10, last=1) for i in range(6)], tool('Fading', 200, last=14), tool('Deleted', 500, last=2, gone=True))
        shown = usage.ranked(t)
        rows = usage.heat(shown, [x for x in t.values() if x['gone']])
        self.assertEqual({k: [x['name'] for x in v] for k, v in rows.items()},
                         {'hot': ['T0', 'T1', 'T2'], 'warm': ['T3', 'T4', 'T5'], 'cool': ['Fading'], 'cold': ['Deleted']})

    def test_map_sizes_and_colors(self):
        t = ranked(tool('Big', 1000, last=1), tool('Ex', 2000, last=2, gone=True), tool('Small', 50, last=1), tool('pi', runs={1: 50, 20: 50}), tool('NoCategory', 80, last=1, category=None),
                   tool('Bank', 900, last=1, private=True))
        t['Bank']['hidden'] = True
        data = usage.market(t, usage.catalog(), NOW, 'en', '')
        items = {i['name']: i for g in data['groups'] for i in g['items']}
        self.assertEqual(set(items), {'Big', 'Ex', 'Small', 'pi'})
        self.assertAlmostEqual(sum(i['share'] for i in items.values()), 100)
        self.assertGreater(items['Ex']['share'], items['Big']['share'])
        self.assertEqual(items['Ex']['heat'], 'cold')

    def test_two_machines_are_one_person(self):
        here, there = tool('pi', runs={3: 2, 40: 60}), tool('pi', runs={1: 40})
        both = usage.merge([dict(tools=[here]), dict(tools=[there])])
        usage.rank(both, NOW)
        self.assertEqual(ranked(here)['pi']['flow'], 'cooling')
        self.assertEqual(both['pi']['flow'], 'rising' if 42 >= 1.6 * 30 else 'settled')

    def test_counts_survive_an_app_update_once(self):
        def reading(n):
            return dict(at=NOW, tools=[dict(name='A', launches=n, last=NOW, first=NOW, app='/A.app')])
        file = reading(100)
        for count, total in ((None, 100), (7, 107), (7, 107), (9, 109), (2, 111)):
            new = reading(count)
            usage.carry_over(file, new)
            file = new
            self.assertEqual(file['tools'][0]['launches'], total)

    def test_private_and_deleted_tools_stay_out(self):
        t = ranked(tool('Bank', 50, last=1, private=True), tool('Gone', 90, last=1, gone=True), *[tool(f'T{i}', 60 - i, last=1) for i in range(20)])
        for x in t.values():
            x['hidden'] |= x['private']
        made = usage.specs(t, usage.catalog(), NOW, 'en', ['overall', 'category', 'heat'])
        names = [[i['name'] for i in made[v]['items']] for v in ('overall', 'category', 'heat')]
        self.assertFalse(any('Bank' in n for n in names))
        self.assertNotIn('Gone', names[0])
        self.assertIn('Gone', names[2])

    def test_help_runs(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stdout(io.StringIO()), mock.patch.object(sys, 'argv', ['usage.py', '--help']):
            usage.main()


if __name__ == '__main__':
    unittest.main()
