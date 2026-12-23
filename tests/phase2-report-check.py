"""Host-side checks for recording boundaries, attribution and presentation ranking."""
import csv
import runpy
import sqlite3
import tempfile
import unittest
from pathlib import Path

tools = Path(__file__).resolve().parents[1]/'tools'
module = runpy.run_path(str(tools/'phase2-report.py'))
parse = module['parse']
sample = """W 10 1 S 7 10000000000 6000000000 40000000 6 0 100 0 300 2100000 2800000 2
F 7 00A7F3F0 6 18000 12000 18000
F 9 00A7F3F0 12 24000 18000 20000
E 10 1
"""
control = """W 10 2 S 7 10000000000 5000000000 39000000 0 0 100 1 -1 -1 -1 2
E 10 2
"""


class ReportCheck(unittest.TestCase):
    def test_partial(self):
        windows,skip=parse(sample+control+sample.split('E 10')[0])
        self.assertEqual((len(windows),skip),(2,1))
        self.assertEqual(parse(sample.replace('E 10','E 11')),({},1))

    def test_duplicates(self):
        self.assertEqual(len(parse(sample+sample)[0]),1)
        with self.assertRaises(RuntimeError):
            parse(sample+sample.replace('18000','19000'))

    def test_invalid(self):
        self.assertFalse(parse(sample.replace('12000','-1'))[0])
        self.assertFalse(parse(sample.replace('6 0 100','0 0 100'))[0])

    def test_ranking(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE functions(addr,hex,name,complexity,status,source,source_line)')
        db.execute("INSERT INTO functions VALUES(0xA7F3F0,'00A7F3F0','Merge','media','recompilada','unit',1)")
        windows,skip=parse(sample+control)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            module['report'](windows,db,path,skip)
            with (path/'ranking.csv').open(encoding='utf-8-sig') as f:
                ranked=list(csv.DictReader(f))
            self.assertEqual({r['phase'] for r in ranked},{'total','inicio','térmico 0'})
            r=ranked[0]
            self.assertEqual(float(r['calls_frame']),3)
            self.assertEqual(float(r['present_est_ms_frame']),0.0019)
            self.assertEqual(float(r['self_est_ms_frame']),0.0047)
            self.assertIn('30.00 | 16.67 | s/d',(path/'report.md').read_text(encoding='utf8'))

if __name__=='__main__':
    unittest.main()
