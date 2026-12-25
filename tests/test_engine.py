import json, os, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE = '''
RULES = {'down': 'n // 30', 'up': '-(-n // 30)', 'up too': '(n + 29) // 30', 'plus': 'n // 30 + 1'}

def answers(job):
    does = lambda name: tuple(eval(RULES[name], {'n': n}) for n in range(99))
    if job.get('break'):
        raise RuntimeError('broken on purpose')
    return dict(answers={k: {job.get('path', 'fee.py'): f'def fee(n):\\n    return {v}\\n'} for k, v in RULES.items()},
                shows=lambda name: all(does(name)[n] == want for n, want in job['rows']), does=does,
                open=[dict(spot='tax', asks='no row')])
'''


@unittest.skipUnless(os.environ.get('ARCHIMEDES'), 'ARCHIMEDES is not set')
class Engine(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.addCleanup(self.box.cleanup)
        box = pathlib.Path(self.box.name)
        (box / 'emit').mkdir()
        (box / 'emit/__init__.py').write_text('')
        (box / 'emit/fees.py').write_text(MODULE)
        (box / 'engine.py').write_bytes((ROOT / 'engine.py').read_bytes())
        self.home, self.out = box, box / 'out'

    def fire(self, **job):
        (self.home / 'job.json').write_text(json.dumps(dict(dict(emit='fees', node='Fee', out=str(self.out)), **job)))
        done = subprocess.run([sys.executable, str(self.home / 'engine.py'), str(self.home / 'job.json')], capture_output=True, text=True)
        told = json.loads(done.stdout)
        self.assertEqual(done.returncode, int(told['state'] == 'failed'))
        return told

    def test_one_answer_is_written(self):
        told = self.fire(rows=[[31, 2], [30, 1]])
        self.assertEqual((told['state'], told['answer'], list(told['files'])), ('written', 'up', ['fee.py']))
        self.assertIn('-(-n // 30)', (self.out / 'fee.py').read_text())
        self.assertEqual(told['open'], [dict(spot='tax', asks='no row')])
        self.assertEqual(told, self.fire(rows=[[31, 2], [30, 1]]))

    def test_several_are_named_and_nothing_is_written(self):
        told = self.fire(rows=[[31, 2]])
        self.assertEqual((told['state'], [(r['name'], r['same']) for r in told['rivals']]), ('choose', [('up', ['up too']), ('plus', [])]))
        self.assertFalse(self.out.exists())

    def test_a_pick_is_written_only_from_the_rivals(self):
        self.assertEqual(self.fire(rows=[[31, 2]], pick='plus')['state'], 'written')
        self.assertIn('n // 30 + 1', (self.out / 'fee.py').read_text())
        told = self.fire(rows=[[31, 2]], pick='down')
        self.assertEqual(told, dict(state='failed', why="ValueError: 'down' is not among the answers that fit"))

    def test_none_is_said(self):
        told = self.fire(rows=[[31, 7]])
        self.assertEqual((told['state'], told['tried'], self.out.exists()), ('none', 4, False))

    def test_a_broken_module_and_a_path_outside_fail_by_name(self):
        self.assertEqual(self.fire(rows=[], **{'break': 1}), dict(state='failed', why='RuntimeError: broken on purpose'))
        for path in ('../x.py', '/tmp/x.py'):
            self.assertIn('is outside', self.fire(rows=[[31, 2], [30, 1]], path=path)['why'])


if __name__ == '__main__':
    unittest.main()
