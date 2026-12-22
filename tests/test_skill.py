"""python3 -m unittest discover tests"""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'skills/tier-list/scripts/tier_list.py'
sys.path.insert(0, str(SCRIPT.parent))
import tier_list  # noqa: E402


def make(**spec):
    return tier_list.build(spec, ROOT)


class Skill(unittest.TestCase):
    def test_tiers_icons_and_unranked(self):
        data, errors, notes = make(name='T', items=[{'name': 'LazyGit', 'tier': 's'}, 'fzf', {'name': 'Mine', 'tier': 'B'}])
        self.assertEqual(errors, [])
        a, b, c = data['lists'][0]['items']
        self.assertEqual((a['id'], a['tier'], b['tier'], c['tier']), ('cli-lazygit', 't0', '', 't2'))
        self.assertEqual(notes, ['Mine: no icon, so it gets a letter tile'])

    def test_own_tiers(self):
        data, errors, _ = make(name='T', tiers=['Buy', {'label': 'Skip', 'color': '#111111'}], items=[{'name': 'x', 'tier': 'skip'}])
        self.assertEqual(errors, [])
        self.assertEqual(data['lists'][0]['items'][0]['tier'], 't1')

    def test_korean_topic_has_no_english(self):
        one = make(name='터미널 도구', items=['a'])[0]['lists'][0]
        self.assertEqual((one['title'], one['tiers'][0]['caption']), ('터미널 도구 티어 리스트', '필수'))
        self.assertEqual(make(name='Tools', items=['a'])[0]['lists'][0]['title'], '')

    def test_problems_are_listed_together(self):
        _, errors, _ = make(name='T', items=[{'name': 'a', 'tier': 'Z'}, {'name': 'A'}, {'tier': 'S'}])
        self.assertEqual(len(errors), 3)

    def test_unsafe_icons_fall_back(self):
        data, errors, notes = make(name='T', items=[{'name': 'a', 'icon': 'http://example.com/a.png'}, {'name': 'b', 'icon': 'README.md'}])
        self.assertEqual((errors, len(notes)), ([], 2))
        self.assertFalse(any(k.startswith('item-') for k in data['icons']))

    def test_page_escapes_script_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = pathlib.Path(tmp) / 'x.json'
            spec.write_text(json.dumps({'name': '</script><b>', 'items': ['a']}))
            subprocess.run([sys.executable, str(SCRIPT), str(spec), '--no-png'], check=True, capture_output=True)
            self.assertNotIn('</script><b>', spec.with_suffix('.html').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
