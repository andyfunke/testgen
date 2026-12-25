"""The engine's own way in: rows in, the suite's files out, and the open rows by name."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_enclosure import READY, ROOT
if READY:
    from test_enclosure import ROWS
    import slices
FEE = 'def fee_cents(minutes):\n    if type(minutes) is not int or minutes < 0:\n        raise ValueError\n    return min(-(-minutes // 30) * 150, 2000)\n'


@unittest.skipUnless(READY, 'set LEGIS, ARCHIMEDES and SUPERGIT')
class Tests(unittest.TestCase):
    def fire(self, *change):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        at = Path(folder.name)
        slices.admit((ROWS/'parking.md').read_text().replace(*change), at/'ast', 'test')
        (at/'job.json').write_text(json.dumps(dict(emit='tests', node='Fee', scope='card:Fee', store=str(at/'ast'), out=str(at/'out'))))
        done = subprocess.run([sys.executable, '-B', ROOT/'engine.py', at/'job.json'], capture_output=True, text=True)
        return at, json.loads(done.stdout)

    def test_a_closed_scope_comes_back_as_its_suite(self):
        at, told = self.fire('', '')
        self.assertEqual((told['state'], told['open']), ('written', []))
        (at/'fee.py').write_text(FEE)
        for text, code in ((FEE, 0), (FEE.replace('2000', '2001'), 1)):
            (at/'fee.py').write_text(text)
            done = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', at/'out'],
                                  env={**os.environ, 'PYTHONPATH': str(at)}, capture_output=True, text=True)
            self.assertEqual(done.returncode, code, done.stderr[-500:])

    def test_rows_that_give_no_test_are_named_and_nothing_is_written(self):
        at, told = self.fire('150 * ceil(minutes / 30)', '100 * ceil(minutes / 30)')
        self.assertEqual((told['state'], (at/'out').exists()), ('none', False))
        self.assertIn('R04.1-Fee', [spot['spot'] for spot in told['open']])


if __name__ == '__main__':
    unittest.main()
