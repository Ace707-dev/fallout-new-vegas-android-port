"""Regression checks for the local index. Pass the output folder to check real data."""
import runpy
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

tools = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(tools))
fm = runpy.run_path(str(tools / 'function-map.py'))
folder = Path(sys.argv.pop()) if len(sys.argv) == 2 and not sys.argv[1].startswith('-') else None


class MapChecks(unittest.TestCase):
    def test_edges(self):
        code = b'M32(esp) = 0x1005u; SPILL(); f_1010(c);\nrt_call(c, eax);'
        for displacement in (11, 12):
            image = bytes([232, displacement, 0, 0, 0])
            direct, indirect = fm['edges'](code, 4096, 9, 4096, image)
            self.assertEqual(direct[1:6], (4112, 'direct', 9, 4101, displacement == 11))
            self.assertEqual(indirect[1:4], (None, 'dynamic', 10))

    def test_cost(self):
        cost = fm['complexity']
        self.assertEqual(cost(15, 1, 0, 0, 0), 'baja')
        self.assertEqual(cost(15, 1, 1, 0, 0), 'media')
        self.assertEqual(cost(15, 1, 0, 1, 0), 'alta')

    def test_logs(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript(fm['SCHEMA'])
        text = ('main-profile: tid=5 samples=56\n  1.0% f_B9DAE0\n'
                'FNVCache: session=1 mode=S window=2 frames=30 fps=30 cpu_ms_frame=2 max_ms=5 l_radius=90\n')
        with tempfile.TemporaryDirectory() as tmp:
            for filename in ['a.txt','b.log']:
                (Path(tmp)/filename).write_text(text,encoding='utf8')
            fm['evidence'](db, Path(tmp), {0xB9DAE0})
        self.assertEqual(db.execute('SELECT pct FROM samples').fetchall(), [(1.0,)])
        self.assertEqual(db.execute('SELECT calls,cpu_ms_frame FROM metrics').fetchall(), [(90,None)])
        self.assertEqual(db.execute('SELECT count(*) FROM copies').fetchone(), (2,))

    @unittest.skipUnless(folder, 'Provide output directory to verify Steam data')
    def test_catalog(self):
        db = sqlite3.connect((folder.resolve()/'functions.sqlite').as_uri()+'?mode=ro', uri=True)
        self.addCleanup(db.close)
        def scalar(sql):
            return db.execute(sql).fetchone()[0]
        self.assertEqual(scalar('pragma integrity_check'), 'ok')
        self.assertEqual(scalar('select count(*) from functions'), 92770)
        self.assertEqual(scalar('select count(*) from edges where verified_e8=0'), 0)
        self.assertEqual(scalar('select count(*) from edges where verified_e8=1'), 416660)
        self.assertEqual(scalar('select count(*) from edges where caller=0xb5dac0 and callee=0xb9dae0'), 3)
        self.assertEqual(scalar('select sum(direct_sites+indirect_sites) from functions'),scalar('select count(*) from edges'))


if __name__ == '__main__':
    unittest.main()
