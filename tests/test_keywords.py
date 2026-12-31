import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.keywords import compare, imports, phrase
from scripts.workflow import ROOT, ROUTES, STAGES

EX = ROOT / "examples"


class KeywordTests(unittest.TestCase):
    def setUp(self):
        self.before = json.loads((EX / "before.json").read_text())
        self.after = json.loads((EX / "after.json").read_text())
        self.extra = list(imports(EX / 'queries.csv', self.before['url']))

    def test_route(self):
        for route in ROUTES.values():
            self.assertEqual(list(STAGES)[route[0]], "keyword-preservation")

    def test_page_filter(self):
        self.assertEqual(self.extra, [('tiles per box', 'query')])
        with self.assertRaises(ValueError):
            list(imports(EX / 'queries.csv', 'https://example.org/tiles', True))

    def test_unscoped(self):
        with tempfile.TemporaryDirectory() as home:
            f = Path(home) / 'Queries.csv'
            f.write_text('Top queries,Clicks,Impressions,CTR,Position\n"tile, cost",1,10,10%,3', encoding='utf-8-sig')
            with self.assertRaises(ValueError):
                list(imports(f, self.before['url']))
            self.assertEqual(list(imports(f, self.before['url'], True)), [('tile, cost','query')])

    def test_unchanged(self):
        result = compare(self.before, self.after, self.extra)
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["changed_fields"], [])

    def test_body_loss_even_with_title(self):
        self.after['body'] = 'How many boxes of tiles?'
        self.assertIn('tile calculator missing from body', compare(self.before, self.after)['issues'])

    def test_section_move(self):
        self.after['body'] += ' Check tiles per box.'
        self.after['faq'] = ''
        self.assertIn('tiles per box missing from faq', compare(self.before,self.after,self.extra)['issues'])

    def test_locked(self):
        for key in ('url','title','description','canonical','links','headings','metadata'):
            value = self.before[key]
            revised = dict(self.after)
            revised[key] = {str: 'changed', list: [], dict: {}}[type(value)]
            self.assertEqual(compare(self.before,revised)['changed_fields'], [key])

    def test_stuffing(self):
        self.after['body'] += ' Tile calculator. Tile calculator.'
        self.assertIn('stuffing', str(compare(self.before,self.after)['issues']))

    def test_word_boundaries(self):
        self.assertEqual(phrase('TiLe–Calculator'), 'tile calculator')
        self.after['body'] = 'Tile calculators for boxes of tiles.'
        self.assertEqual(compare(self.before,self.after)['status'], 'hold')

    def test_missing_fields(self):
        del self.after['faq']
        with self.assertRaises(ValueError):
            compare(self.before,self.after)

    def test_no_forced_insertion(self):
        self.assertEqual(compare(self.before,self.after,[('new suggestion','query')])['issues'], [])

    def test_cli(self):
        original = (EX/'before.json').read_bytes()
        for name, code in [('lost.json',1),('after.json',0),(None,0)]:
            args = [sys.executable, '-B', ROOT/'scripts/keywords.py', EX/'before.json']
            if name:
                args.append(EX/name)
            p = subprocess.run([*args,'--csv',EX/'queries.csv'], capture_output=True)
            self.assertEqual(p.returncode,code,p.stderr)
            self.assertIn("coverage",json.loads(p.stdout))
        self.assertEqual(original,(EX/'before.json').read_bytes())

    def test_new_phrase_lock(self):
        lock = [('body', 'keyword intention')]
        for replacement in ('search intent', 'keyword intentions', 'Keyword intention',
                            'keyword-intention', 'keyword\nintention'):
            draft = dict(self.after, body=self.after['body'] + ' ' + replacement,
                         faq=self.after['faq'] + ' keyword intention')
            self.assertEqual(compare(self.before, draft, required=lock)['status'], 'hold')
        draft = dict(self.after, body=self.after['body'] + ' Check keyword intention.')
        result = compare(self.before, draft, required=lock)
        self.assertFalse(result['issues'])
        self.assertEqual(result['required_exact'][0]['after'], 1)

    def test_lock_cli(self):
        cmd = [sys.executable, '-B', ROOT/'scripts/keywords.py', EX/'before.json',
               EX/'after.json', '--require', 'faq', 'tiles per box']
        for extra, code in [([], 0), (['--require', 'body', 'keyword intention'], 1),
                            (['--require', 'invalid', 'x'], 2)]:
            self.assertEqual(subprocess.run(cmd + extra, capture_output=True).returncode, code)

    def test_audit_csv_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder) / 'audit.csv'
            for header in ['Assigned destination URL', 'Final primary destination',
                           'Primary destination', 'Recommended destination']:
                f.write_text(f'Original keyword,{header},Supporting guide URL,Original assigned URL\n'
                             'keep me,/a/,/b/,/c/\nother,/a/#mode,/a/,/a/', encoding='utf8')
                self.assertEqual(list(imports(f, '/a/')), [('keep me', 'keyword')])
                with self.assertRaises(ValueError):
                    list(imports(f, '/b/'))
            f.write_text('Keyword,URL,Primary destination\nx,/a/,/b/', encoding='utf8')
            with self.assertRaises(ValueError):
                list(imports(f, '/a/'))
